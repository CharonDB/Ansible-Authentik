# 68 — `endpoint.device_access_group`

| Field | Value |
|---|---|
| Priority | `68` |
| Tier | `P4` |
| Impact | Low |
| Work | Medium |
| Status | Deferred — enterprise/preview |
| Proposed FQCN | `charondb.authentik.endpoint.device_access_group` |

## Outcome

Manage endpoint device-access groups.

## Why this priority

Supports grouping and access assignment for endpoint devices.

## Dependencies

Endpoint domain contract; device/role relationships.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Device inventory lifecycle.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/endpoint-devices/
