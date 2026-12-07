# 39 — `event.rule`

| Field | Value |
|---|---|
| Priority | `39` |
| Tier | `P3` |
| Impact | Medium |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.event.rule` |

## Outcome

Manage notification rules.

## Why this priority

Connects events, policies, groups, and transports.

## Dependencies

event.transport; policy.event_matcher.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Event records and notification inbox state.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/sys-mgmt/events/
