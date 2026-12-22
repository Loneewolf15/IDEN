# Signed result (draft 0)

After a step-up check, IDEN gives the service that asked a signed result. The service can check it with IDEN's public key, without calling IDEN again, and keep it as a record.

A step-up check answers one question: is this the right person, live, at this moment, for this exact document?

This is a draft. Field names may change before version 1.

## Format

A JWS in compact form ([RFC 7515](https://www.rfc-editor.org/rfc/rfc7515)), signed with Ed25519 ([RFC 8037](https://www.rfc-editor.org/rfc/rfc8037)). The header is:

```json
{"alg": "EdDSA", "typ": "iden-attestation+jwt", "kid": "<key id>"}
```

IDEN's public keys are a JSON Web Key Set at `/.well-known/jwks.json`. Old public keys stay listed, so old results can still be checked.

## Fields

| Field | Meaning |
|---|---|
| `iss`, `aud`, `iat` | Who signed it, which service it is for, and when |
| `environment` | `production` or `sandbox` |
| `session_id` | The check this result belongs to |
| `subject` | IDEN's identifier for the person. Never a national ID number |
| `purpose` | Why the check was made, such as `affidavit_signing` |
| `document_hash` | Lowercase hex SHA-256 of the exact document |
| `verified` | `true` only if every part of the check passed |
| `mode` | `active` or `passive` |
| `liveness_pass`, `liveness_score` | Whether a live person was present |
| `match_pass`, `match_band` | Whether the face matched: `strong`, `borderline` or `no_match` |
| `challenge_types` | Movements the person was asked to make |
| `started_at`, `completed_at` | UTC times |
| `device_class` | The kind of device used |

If the service asked for the person to be watched through the whole session, the result also has `civ_samples`, `civ_min_match_band` and `civ_flags`. A flag stays listed even if the person later passed a new check.

A result never contains images, video, face templates, document numbers or an exact face match score. Repeated exact scores could help someone rebuild a face template.

## Checking a result

Refuse the result unless **all** of these are true:

1. `alg` is exactly `EdDSA` and `typ` is exactly `iden-attestation+jwt`. Never let the result choose the algorithm.
2. The signature is valid for the public key with the same `kid`.
3. `aud` is your own service identifier.
4. `document_hash` matches the document you hold. Work it out yourself.
5. `session_id` is the check you opened for this person. Two people can sign the same document, so without this one signer's result would pass for the other's.
6. `environment` is `production`, unless you are testing.
7. `verified` is `true`. **Failed checks are signed too, so a valid signature alone does not mean the person passed.**

## Open questions

- Every service now sees the same `subject` for one person, so two services could compare notes. Should each get a different one?
- How should a service learn that a signing key was stolen?
- Is a liveness score useful to a service, or is pass or fail safer?
