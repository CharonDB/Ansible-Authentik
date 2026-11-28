# 06 — `crypto.certificate_key_pair`

| Field | Value |
|---|---|
| Priority | `06` |
| Tier | `P0` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.crypto.certificate_key_pair` |

## Outcome

Manage signing/encryption certificate-key pairs safely.

## Why this priority

OAuth2, SAML, and WS-Federation commonly reference key pairs.

## Dependencies

Secret-safe serialization.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Exposing private key material in results.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/sys-mgmt/certificates/
