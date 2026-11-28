# 08 — `policy.expression`

| Field | Value |
|---|---|
| Priority | `08` |
| Tier | `P1` |
| Impact | Very high |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.policy.expression` |

## Outcome

Manage reusable expression policies.

## Why this priority

Expression policies cover custom authorization logic when built-ins are insufficient.

## Dependencies

Policy domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Executing or testing arbitrary expressions as part of CRUD.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/policies/
