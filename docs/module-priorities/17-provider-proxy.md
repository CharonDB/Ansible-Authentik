# 17 — `provider.proxy`

| Field | Value |
|---|---|
| Priority | `17` |
| Tier | `P1` |
| Impact | Very high |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.proxy` |

## Outcome

Manage reverse-proxy providers.

## Why this priority

High-value path for applications without native SSO support.

## Dependencies

Provider base; flows; outpost for non-embedded use.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Outpost deployment and reconciliation.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
