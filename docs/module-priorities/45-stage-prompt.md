# 45 — `stage.prompt`

| Field | Value |
|---|---|
| Priority | `45` |
| Tier | `P3` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.prompt` |

## Outcome

Manage prompt stages that collect custom user data.

## Why this priority

Prompts unlock custom enrollment, recovery, and workflow data collection.

## Dependencies

Stage base; stage.prompt_field.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Prompt field creation.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
