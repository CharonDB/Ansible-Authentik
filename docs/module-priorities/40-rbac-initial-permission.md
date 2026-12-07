# 40 — `rbac.initial_permission`

| Field | Value |
|---|---|
| Priority | `40` |
| Tier | `P3` |
| Impact | Medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.rbac.initial_permission` |

## Outcome

Manage initial-permission rules.

## Why this priority

Useful for hardened multi-admin environments and object ownership.

## Dependencies

rbac.role; permission lookup.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Runtime permission assignments.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/rbac/
