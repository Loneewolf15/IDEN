# IDEN

**Prove who you are once. Use it anywhere, and see everyone who has your details.**

IDEN is identity infrastructure being built in Nigeria, for Africa first. A person verifies with a document and a live face check. After that, they approve each request for their identity with their own face, and choose what to share.

This repository is the open part of IDEN: the protocol, and the code that lets anyone check a result without having to trust us.

> **Status: early development.** Nothing here is ready for real identity decisions. The formats are drafts and will change.

## The problem

- People prove who they are again and again, handing copies of their documents to each new service.
- Once a copy is handed over, they rarely know who opened it, or how to take it back.
- Smaller developers and researchers have few open tools for building identity checks that suit African documents, phones and networks.

## What we are building

| | What it means |
|---|---|
| **Verify once, reuse** | Sign in to a service with your identity check already done. |
| **Approve with your face** | A request shows each detail asked for, why, and what happens if you say no. |
| **Share less** | Answer "is this person over 18?" without giving a birth date. |
| **See and withdraw** | A record of who has your details and each time they opened them. Where the law makes a company keep a record, we say so. |
| **A limit on AI agents** | A service can ask if it is dealing with an agent and if a verified person is behind it. The person sets what the agent may do. |

These are design goals. The table below says what exists.

## What exists today

| Part | State |
|---|---|
| Signed result format | Draft, in [`spec/signed-result.md`](spec/signed-result.md) |
| Result checker in Python | Works, in [`python/`](python/) |
| Server for step-up checks | Sandbox in private development. It uses test frames, not real faces |
| Document reader | In private development. Trained and tested on invented documents only |
| Phone app and business console | Clickable prototype |
| Request, approval and withdrawal formats | Not written yet |

## Try the checker

You need Python 3.11 or newer.

```
cd python
python -m pip install -r requirements.txt
python example.py
python -m unittest
```

The example signs a result with a throwaway key, checks it, then shows it being refused after one character of the document changes.

## Principles

1. **A face is not a secret.** Anyone can photograph it, so IDEN uses a live face to unlock a key and never as the key itself.
2. **No raw face images or plain face templates stored** in the production system.
3. **A failed check says so.** Failures are signed too, and a check that could not be finished is never reported as passed.
4. **Reading a document is not proving it.** A clear photo of a card does not show that the card is genuine. That needs its chip or its issuer.
5. **Accuracy is published with its conditions**: skin tone, light and phone type. Until we have measured something properly, we publish no number.

## Taking part

The most useful help now is criticism of the draft format. [Open an issue](../../issues) if something is unclear, unsafe or missing. We would especially like to hear from people who work on identity, privacy, accessibility and African languages.

**Never post a real document, face photo or ID number in an issue.** To report a security problem, see [`SECURITY.md`](SECURITY.md).

## Licence

[Apache License 2.0](LICENSE). You may use, change and share this code, including in commercial products, under its terms. The licence does not give permission to use the IDEN name or logo as your own.

Unless you say otherwise, anything you contribute is under the same licence.
