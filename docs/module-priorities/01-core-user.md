# 01 — `core.user`

| Field | Value |
|---|---|
| Priority | `01` |
| Tier | `P0` |
| Impact | Very high |
| Work | Small |
| Status | Existing — stabilize |
| Proposed FQCN | `charondb.authentik.core.user` |

## Outcome

Reliable user CRUD with idempotence, check mode, and complete docs.

## Why this priority

Foundational identity object; already implemented but still marked WIP.

## Dependencies

None.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Password-setting, recovery, impersonation, and export actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
