# 18 — `outpost.instance`

| Field | Value |
|---|---|
| Priority | `18` |
| Tier | `P1` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.outpost.instance` |

## Outcome

Manage outpost instances and provider assignments.

## Why this priority

Proxy, LDAP, Radius, and RAC deployments depend on outposts.

## Dependencies

Provider IDs; outpost domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Service-connection creation.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/outposts/
