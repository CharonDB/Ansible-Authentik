# 31 — `property_mapping.source_scim`

| Field | Value |
|---|---|
| Priority | `31` |
| Tier | `P2` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.property_mapping.source_scim` |

## Outcome

Manage SCIM source mappings.

## Why this priority

Supports custom schemas and non-default attribute mapping.

## Dependencies

Property-mapping base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

SCIM source/provider CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/property-mappings/
