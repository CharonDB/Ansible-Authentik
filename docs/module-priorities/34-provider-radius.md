# 34 — `provider.radius`

| Field | Value |
|---|---|
| Priority | `34` |
| Tier | `P2` |
| Impact | Medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.radius` |

## Outcome

Manage Radius providers.

## Why this priority

Supports network authentication with Authentik flows and policies.

## Dependencies

Provider base; flows; certificate; outpost.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Radius clients and network infrastructure.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
