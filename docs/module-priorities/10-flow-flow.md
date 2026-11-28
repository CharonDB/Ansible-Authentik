# 10 — `flow.flow`

| Field | Value |
|---|---|
| Priority | `10` |
| Tier | `P1` |
| Impact | Very high |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.flow.flow` |

## Outcome

Manage authentication, enrollment, authorization, recovery, and other flows.

## Why this priority

Flows define user-facing processes and unlock custom automation.

## Dependencies

Flow domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Flow execution/import/export actions.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/flow/
