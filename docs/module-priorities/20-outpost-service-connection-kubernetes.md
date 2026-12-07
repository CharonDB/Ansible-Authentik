# 20 — `outpost.service_connection_kubernetes`

| Field | Value |
|---|---|
| Priority | `20` |
| Tier | `P1` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.outpost.service_connection_kubernetes` |

## Outcome

Manage Kubernetes service connections for outposts.

## Why this priority

Important deployment path for Kubernetes environments.

## Dependencies

Outpost domain base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Provider creation and cluster provisioning.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/outposts/
