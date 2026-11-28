# 27 — `property_mapping.source_ldap`

| Field | Value |
|---|---|
| Priority | `27` |
| Tier | `P2` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.property_mapping.source_ldap` |

## Outcome

Manage LDAP attribute and group mappings.

## Why this priority

Practical LDAP integrations require schema-specific mapping.

## Dependencies

Property-mapping base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

LDAP source connection itself.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/property-mappings/
