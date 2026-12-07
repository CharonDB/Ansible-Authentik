# 19 — `outpost.service_connection_docker`

| Field | Value |
|---|---|
| Priority | `19` |
| Tier | `P1` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.outpost.service_connection_docker` |

## Outcome

Manage Docker service connections for outposts.

## Why this priority

Common self-hosted outpost deployment target.

## Dependencies

Outpost domain base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Kubernetes-specific options.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/outposts/
