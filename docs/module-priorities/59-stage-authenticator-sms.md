# 59 — `stage.authenticator_sms`

| Field | Value |
|---|---|
| Priority | `59` |
| Tier | `P4` |
| Impact | Low–medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.authenticator_sms` |

## Outcome

Manage SMS authenticator stages.

## Why this priority

Useful where SMS MFA is required, but provider credentials and security tradeoffs add work.

## Dependencies

Stage base; SMS provider credentials.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

External SMS account provisioning.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
