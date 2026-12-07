# 14 — `stage.authenticator_validate`

| Field | Value |
|---|---|
| Priority | `14` |
| Tier | `P1` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.authenticator_validate` |

## Outcome

Manage MFA authenticator-validation stages.

## Why this priority

Enables MFA enforcement and contains security-sensitive defaults.

## Dependencies

Stage base; authenticator enrollment stages for full flows.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Authenticator device CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
