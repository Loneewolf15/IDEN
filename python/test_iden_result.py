import hashlib
import unittest

from example import encode, pretend_iden
from iden_result import ResultError, check_result

DOCUMENT = b"a test document"
HASH = hashlib.sha256(DOCUMENT).hexdigest()


class CheckResult(unittest.TestCase):
    def refuse(self, result, jwks, reason, audience="example-service", document_hash=HASH,
               session_id="demo-session", environment="sandbox"):
        with self.assertRaisesRegex(ResultError, reason):
            check_result(result, jwks, audience, document_hash, session_id, environment)

    def test_good_result(self):
        result, jwks = pretend_iden(DOCUMENT)
        claims = check_result(result, jwks, "example-service", HASH, "demo-session", "sandbox")
        self.assertEqual(claims["purpose"], "affidavit_signing")

    def test_signed_failure_is_refused(self):
        for value in (False, "true", 1, None):
            self.refuse(*pretend_iden(DOCUMENT, verified=value), "did not pass")

    def test_wrong_service_document_or_environment(self):
        result, jwks = pretend_iden(DOCUMENT)
        self.refuse(result, jwks, "another service", audience="someone-else")
        self.refuse(result, jwks, "different document", document_hash="0" * 64)
        self.refuse(result, jwks, "from sandbox", environment="production")

    def test_result_of_another_signer_of_the_same_document(self):
        result, jwks = pretend_iden(DOCUMENT, session_id="someone-else")
        self.refuse(result, jwks, "different check")

    def test_other_key(self):
        result, _ = pretend_iden(DOCUMENT)
        _, other_jwks = pretend_iden(DOCUMENT)
        self.refuse(result, other_jwks, "not signed by IDEN")
        self.refuse(result, {"keys": []}, "not signed by IDEN")

    def test_changed_claims(self):
        result, jwks = pretend_iden(DOCUMENT, verified=False)
        header, _, signature = result.split(".")
        better = pretend_iden(DOCUMENT)[0].split(".")[1]
        self.refuse(f"{header}.{better}.{signature}", jwks, "not signed by IDEN")

    def test_result_cannot_choose_the_algorithm(self):
        result, jwks = pretend_iden(DOCUMENT)
        header = encode(b'{"alg":"none","typ":"iden-attestation+jwt","kid":"demo"}')
        self.refuse(f"{header}.{result.split('.')[1]}.", jwks, "not an IDEN result")

    def test_rubbish(self):
        _, jwks = pretend_iden(DOCUMENT)
        for text in ("", "a.b", "a.b.c", "....", "W10.W10.W10", "é.é.é"):
            self.refuse(text, jwks, "damaged")


if __name__ == "__main__":
    unittest.main()
