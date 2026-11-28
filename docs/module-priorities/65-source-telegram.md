# 65 — `source.telegram`

| Field | Value |
|---|---|
| Priority | `65` |
| Tier | `P4` |
| Impact | Low |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.source.telegram` |

## Outcome

Manage Telegram sources.

## Why this priority

Narrow social-login and account-linking integration.

## Dependencies

Source base; flows; mappings.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

User connection actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/sources/
