# 52 — `provider.rac`

| Field | Value |
|---|---|
| Priority | `52` |
| Tier | `P4` |
| Impact | Low–medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.rac` |

## Outcome

Manage Remote Access Control providers.

## Why this priority

Useful for RDP, VNC, and SSH access but specialized and settings-heavy.

## Dependencies

Provider base; flows; outpost.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

RAC connection/session operations.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
