# 21 — `provider.saml`

| Field | Value |
|---|---|
| Priority | `21` |
| Tier | `P1` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.saml` |

## Outcome

Manage SAML providers.

## Why this priority

Common enterprise SSO protocol with significant metadata and crypto configuration.

## Dependencies

Provider base; flows; mappings; certificate keys.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Metadata import/export and preview actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
