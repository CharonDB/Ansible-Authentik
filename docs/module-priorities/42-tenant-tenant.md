# 42 — `tenant.tenant`

| Field | Value |
|---|---|
| Priority | `42` |
| Tier | `P3` |
| Impact | Medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.tenant.tenant` |

## Outcome

Manage tenant-wide configuration.

## Why this priority

Useful for multi-tenant deployments but has broad blast radius.

## Dependencies

Tenant domain contract; flow and brand references.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Tenant creation recovery actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/sys-mgmt/tenants/
