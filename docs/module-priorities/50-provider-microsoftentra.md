# 50 — `provider.microsoftentra`

| Field | Value |
|---|---|
| Priority | `50` |
| Tier | `P4` |
| Impact | Medium |
| Work | Medium |
| Status | Planned — enterprise |
| Proposed FQCN | `charondb.authentik.provider.microsoftentra` |

## Outcome

Manage Microsoft Entra synchronization providers.

## Why this priority

Valuable for Entra tenants and a strong second provider-base validation case.

## Dependencies

Provider base; mappings; enterprise license; client secret.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Sync triggers/status and provisioned records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
