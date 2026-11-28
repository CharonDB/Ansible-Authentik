# 41 — `core.brand`

| Field | Value |
|---|---|
| Priority | `41` |
| Tier | `P3` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.core.brand` |

## Outcome

Manage brand configuration and selected flows.

## Why this priority

Branding and flow selection matter for multi-domain and user-facing deployments.

## Dependencies

Core domain base; flow IDs.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

File upload/storage management.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
