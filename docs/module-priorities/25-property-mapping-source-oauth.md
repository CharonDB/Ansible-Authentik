# 25 — `property_mapping.source_oauth`

| Field | Value |
|---|---|
| Priority | `25` |
| Tier | `P2` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.property_mapping.source_oauth` |

## Outcome

Manage incoming OAuth claim/group mappings.

## Why this priority

Needed to control how external claims become Authentik user and group data.

## Dependencies

Property-mapping base; source.oauth.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Provider-side scope mappings.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/property-mappings/
