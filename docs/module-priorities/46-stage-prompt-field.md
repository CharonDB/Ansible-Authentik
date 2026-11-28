# 46 — `stage.prompt_field`

| Field | Value |
|---|---|
| Priority | `46` |
| Tier | `P3` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.prompt_field` |

## Outcome

Manage fields used by prompt stages.

## Why this priority

Prompt stages are only useful when their fields can be defined and ordered.

## Dependencies

Prompt domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Prompt-stage lifecycle.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
