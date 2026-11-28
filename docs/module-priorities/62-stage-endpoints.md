# 62 — `stage.endpoints`

| Field | Value |
|---|---|
| Priority | `62` |
| Tier | `P4` |
| Impact | Low |
| Work | Large |
| Status | Planned — enterprise/preview |
| Proposed FQCN | `charondb.authentik.stage.endpoints` |

## Outcome

Manage endpoint-device flow stages.

## Why this priority

Supports newer device-aware and conditional-access workflows.

## Dependencies

Stage base; endpoint connectors; SDK/version validation.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Endpoint device operational records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
