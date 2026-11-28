# 60 — `stage.authenticator_duo`

| Field | Value |
|---|---|
| Priority | `60` |
| Tier | `P4` |
| Impact | Low–medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.authenticator_duo` |

## Outcome

Manage Duo authenticator stages.

## Why this priority

Enterprise MFA integration with credential and import behavior.

## Dependencies

Stage base; Duo credentials.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Device import actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
