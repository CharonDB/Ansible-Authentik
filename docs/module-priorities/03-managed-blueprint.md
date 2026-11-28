# 03 — `managed.blueprint`

| Field | Value |
|---|---|
| Priority | `03` |
| Tier | `P0` |
| Impact | Very high |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.managed.blueprint` |

## Outcome

Manage and apply Authentik blueprint instances.

## Why this priority

Provides broad IaC coverage while granular modules are still being built.

## Dependencies

Shared CRUD and lookup foundations.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Generating blueprint YAML or replacing granular modules.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/blueprints/
