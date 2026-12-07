# 36 — `policy.reputation`

| Field | Value |
|---|---|
| Priority | `36` |
| Tier | `P3` |
| Impact | Medium |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.policy.reputation` |

## Outcome

Manage reputation policies.

## Why this priority

Allows access decisions based on failed attempts and reputation signals.

## Dependencies

Policy base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Reputation score operational records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/policies/
