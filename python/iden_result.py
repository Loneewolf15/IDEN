"""Check a signed IDEN result. The rules are in spec/signed-result.md (draft 0)."""

import base64
import hmac
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

RESULT_TYPE = "iden-attestation+jwt"


class ResultError(ValueError):
    """The result must not be relied on."""


def _decode(text: str) -> bytes:
    return base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)


def check_result(
    result: str,
    jwks: dict,
    audience: str,
    document_hash: str,
    session_id: str,
    environment: str = "production",
) -> dict:
    """Return the fields of a result that passed, or raise ResultError.

    `document_hash` is the lowercase hex SHA-256 that you worked out from your own copy.
    `session_id` is the check you opened for this person. Two people can sign the same
    document, and only the session says whose result this is.
    """
    try:
        header_part, claims_part, signature = result.split(".")
        header = json.loads(_decode(header_part))
        # The algorithm is fixed here and never taken from the result.
        if header["alg"] != "EdDSA" or header["typ"] != RESULT_TYPE:
            raise ResultError("not an IDEN result")
        key = next(k for k in jwks["keys"] if k["kid"] == header["kid"])
        if key["kty"] != "OKP" or key["crv"] != "Ed25519":
            raise ResultError("wrong kind of key")
        Ed25519PublicKey.from_public_bytes(_decode(key["x"])).verify(
            _decode(signature), f"{header_part}.{claims_part}".encode()
        )
        claims = json.loads(_decode(claims_part))
        signed_for, signed_hash = claims["aud"], str(claims["document_hash"])
        signed_session = claims["session_id"]
        signed_environment, verified = claims["environment"], claims["verified"]
    except ResultError:
        raise
    except (ValueError, KeyError, TypeError, StopIteration, InvalidSignature) as error:
        raise ResultError("the result is damaged or was not signed by IDEN") from error

    if signed_for != audience:
        raise ResultError("the result was made for another service")
    if not hmac.compare_digest(signed_hash.encode(), document_hash.encode()):
        raise ResultError("the result is for a different document")
    if signed_session != session_id:
        raise ResultError("the result is from a different check")
    if signed_environment != environment:
        raise ResultError(f"the result is from {signed_environment}, not {environment}")
    if verified is not True:
        raise ResultError("the person did not pass the check")
    return claims
