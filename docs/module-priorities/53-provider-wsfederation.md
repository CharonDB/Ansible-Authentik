# 53 — `provider.wsfederation`

| Field | Value |
|---|---|
| Priority | `53` |
| Tier | `P4` |
| Impact | Low |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.wsfederation` |

## Outcome

Manage WS-Federation providers.

## Why this priority

Needed for a narrow set of legacy enterprise integrations.

## Dependencies

Provider base; mappings; certificate keys.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Metadata and preview actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
