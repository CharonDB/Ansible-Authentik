# 13 — `stage.password`

| Field | Value |
|---|---|
| Priority | `13` |
| Tier | `P1` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.password` |

## Outcome

Manage password validation stages.

## Why this priority

Core verification step for password-based flows.

## Dependencies

Stage base; optional password policies.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Authenticator validation and user login.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
