# 29 — `property_mapping.source_saml`

| Field | Value |
|---|---|
| Priority | `29` |
| Tier | `P2` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.property_mapping.source_saml` |

## Outcome

Manage inbound SAML assertion mappings.

## Why this priority

Maps external assertions to Authentik user and group data.

## Dependencies

Property-mapping base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

SAML source/provider CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/property-mappings/
