# 02 — `core.group`

| Field | Value |
|---|---|
| Priority | `02` |
| Tier | `P0` |
| Impact | Very high |
| Work | Small |
| Status | Existing — stabilize |
| Proposed FQCN | `charondb.authentik.core.group` |

## Outcome

Reliable group CRUD and membership/reference handling.

## Why this priority

Groups are foundational for access assignment and policy bindings.

## Dependencies

core.user patterns.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Role management and bulk membership actions beyond CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
