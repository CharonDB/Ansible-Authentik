# 22 — `core.application_entitlement`

| Field | Value |
|---|---|
| Priority | `22` |
| Tier | `P1` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.core.application_entitlement` |

## Outcome

Manage fine-grained application entitlements.

## Why this priority

Supports application resource-level access and newer PAM-style use cases.

## Dependencies

core.application.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Access-request workflow objects introduced after the pinned SDK.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/
