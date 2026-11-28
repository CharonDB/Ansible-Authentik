# 28 — `source.saml`

| Field | Value |
|---|---|
| Priority | `28` |
| Tier | `P2` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.source.saml` |

## Outcome

Manage inbound SAML sources.

## Why this priority

Enables Authentik to act as a SAML service provider for external identity systems.

## Dependencies

Source base; flows; mappings; certificate keys.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Metadata convenience actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/sources/
