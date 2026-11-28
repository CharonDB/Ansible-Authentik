# 58 — `stage.authenticator_static`

| Field | Value |
|---|---|
| Priority | `58` |
| Tier | `P4` |
| Impact | Medium |
| Work | Small |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.authenticator_static` |

## Outcome

Manage static-token authenticator stages.

## Why this priority

Supports recovery and static token enrollment scenarios.

## Dependencies

Stage base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Static authenticator devices.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
