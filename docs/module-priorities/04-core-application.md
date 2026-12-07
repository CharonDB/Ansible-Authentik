# 04 — `core.application`

| Field | Value |
|---|---|
| Priority | `04` |
| Tier | `P0` |
| Impact | Very high |
| Work | Medium |
| Status | Stub — implement |
| Proposed FQCN | `charondb.authentik.core.application` |

## Outcome

Manage user-facing applications and provider references.

## Why this priority

Applications are central access objects and one half of the application/provider pair.

## Dependencies

core domain base; provider UUIDs for end-to-end use.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Provider creation and access bindings.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
