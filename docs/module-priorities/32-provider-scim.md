# 32 — `provider.scim`

| Field | Value |
|---|---|
| Priority | `32` |
| Tier | `P2` |
| Impact | High |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.provider.scim` |

## Outcome

Manage outbound SCIM providers.

## Why this priority

Enables automated provisioning from Authentik into applications.

## Dependencies

Provider base; mappings; remote token handling.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Sync status/trigger and remote object records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/providers/
