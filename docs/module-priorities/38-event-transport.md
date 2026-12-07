# 38 — `event.transport`

| Field | Value |
|---|---|
| Priority | `38` |
| Tier | `P3` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.event.transport` |

## Outcome

Manage notification transports.

## Why this priority

Enables email/webhook delivery for event automation.

## Dependencies

Event domain contract; secret handling.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Sending test notifications as CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/sys-mgmt/events/
