# 30 — `source.scim`

| Field | Value |
|---|---|
| Priority | `30` |
| Tier | `P2` |
| Impact | High |
| Work | Medium |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.source.scim` |

## Outcome

Manage SCIM sources.

## Why this priority

Allows external systems to provision and deprovision Authentik users and groups.

## Dependencies

Source base; mappings; token handling.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Provisioned user/group records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/sources/
