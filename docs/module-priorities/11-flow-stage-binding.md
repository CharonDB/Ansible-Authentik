# 11 — `flow.stage_binding`

| Field | Value |
|---|---|
| Priority | `11` |
| Tier | `P1` |
| Impact | Very high |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.flow.stage_binding` |

## Outcome

Order and bind stages within flows.

## Why this priority

A flow needs ordered stage bindings to perform useful work.

## Dependencies

flow.flow; stage resources.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Policy bindings and stage creation.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/flow/
