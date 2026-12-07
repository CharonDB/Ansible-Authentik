# 09 — `policy.binding`

| Field | Value |
|---|---|
| Priority | `09` |
| Tier | `P1` |
| Impact | Very high |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.policy.binding` |

## Outcome

Bind policies, groups, and users to target resources.

## Why this priority

Policies do nothing until they are attached to applications, flows, stages, or sources.

## Dependencies

Policy resources; target resource lookup.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Policy creation and target creation.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/customize/policies/
