# 48 — `stage.consent`

| Field | Value |
|---|---|
| Priority | `48` |
| Tier | `P3` |
| Impact | Medium |
| Work | Small |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.stage.consent` |

## Outcome

Manage consent stages.

## Why this priority

Contained, common building block for explicit user consent.

## Dependencies

Stage base.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

User-consent operational records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
