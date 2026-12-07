# 23 — `rbac.role`

| Field | Value |
|---|---|
| Priority | `23` |
| Tier | `P1` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.rbac.role` |

## Outcome

Manage administrative RBAC roles.

## Why this priority

Role-based permission grants are central to current Authentik administration.

## Dependencies

RBAC domain contract; users/groups for assignment.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Permission catalog management.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/rbac/
