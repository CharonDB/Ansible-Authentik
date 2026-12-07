# 33 — `provider.ldap`

| Field | Value |
|---|---|
| Priority | `33` |
| Tier | `P2` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.ldap` |

## Outcome

Manage LDAP providers.

## Why this priority

Exposes Authentik directory data over LDAP for compatible applications.

## Dependencies

Provider base; flows; outpost.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Outpost deployment.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
