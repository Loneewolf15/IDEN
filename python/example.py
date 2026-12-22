"""Sign a pretend result with a throwaway key, then check it. No network, no real data."""

import base64
import hashlib
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from iden_result import RESULT_TYPE, ResultError, check_result


def encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def pretend_iden(document: bytes, **changes) -> tuple[str, dict]:
    """Stands in for IDEN: returns a signed result and the matching public keys."""
    key = Ed25519PrivateKey.generate()
    claims = {
        "aud": "example-service",
        "environment": "sandbox",
        "session_id": "demo-session",
        "purpose": "affidavit_signing",
        "document_hash": hashlib.sha256(document).hexdigest(),
        "verified": True,
    } | changes
    header = {"alg": "EdDSA", "typ": RESULT_TYPE, "kid": "demo"}
    text = ".".join(encode(json.dumps(part).encode()) for part in (header, claims))
    public = encode(key.public_key().public_bytes_raw())
    jwks = {"keys": [{"kty": "OKP", "crv": "Ed25519", "kid": "demo", "x": public}]}
    return f"{text}.{encode(key.sign(text.encode()))}", jwks


def main() -> None:
    document = b"I, Example Person, swear that this is a test."
    result, jwks = pretend_iden(document)
    for name, copy in (("Same document", document), ("One character changed", document + b".")):
        document_hash = hashlib.sha256(copy).hexdigest()
        try:
            check_result(result, jwks, "example-service", document_hash, "demo-session", "sandbox")
            print(f"{name}: accepted")
        except ResultError as error:
            print(f"{name}: refused, {error}")


if __name__ == "__main__":
    main()
