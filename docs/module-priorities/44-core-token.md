# 44 — `core.token`

| Field | Value |
|---|---|
| Priority | `44` |
| Tier | `P3` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.core.token` |

## Outcome

Manage Authentik API and service tokens safely.

## Why this priority

Useful for service automation, but secret read-back and rotation require an explicit policy.

## Dependencies

Core domain base; secret-safe results.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Viewing token keys or rotation as ordinary CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
