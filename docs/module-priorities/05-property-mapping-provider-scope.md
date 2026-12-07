# 05 — `property_mapping.provider_scope`

| Field | Value |
|---|---|
| Priority | `05` |
| Tier | `P0` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.property_mapping.provider_scope` |

## Outcome

Manage OAuth/OIDC scope and claim mappings.

## Why this priority

Practical OAuth providers need controllable scopes and claims.

## Dependencies

Property-mapping domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Other mapping types.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/property-mappings/
