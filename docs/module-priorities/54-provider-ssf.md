# 54 — `provider.ssf`

| Field | Value |
|---|---|
| Priority | `54` |
| Tier | `P4` |
| Impact | Low |
| Work | Medium |
| Status | Planned — enterprise |
| Proposed FQCN | `charondb.authentik.provider.ssf` |

## Outcome

Manage Shared Signals Framework providers.

## Why this priority

Supports specialized security-event streaming use cases.

## Dependencies

Provider base; signing key; enterprise license.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

SSF stream operational records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
