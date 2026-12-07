# 07 — `provider.oauth2`

| Field | Value |
|---|---|
| Priority | `07` |
| Tier | `P0` |
| Impact | Very high |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.oauth2` |

## Outcome

Manage OAuth2/OIDC providers with full CRUD.

## Why this priority

Broadest application integration path and first provider-domain consumer.

## Dependencies

Provider base; application; optional scope mappings and certificate keys.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

DCR, setup URLs, previews, and token operations.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
