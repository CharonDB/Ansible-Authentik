# 69 — `endpoint.fleet_connector`

| Field | Value |
|---|---|
| Priority | `69` |
| Tier | `P4` |
| Impact | Low |
| Work | Large |
| Status | Deferred — enterprise/preview |
| Proposed FQCN | `charondb.authentik.endpoint.fleet_connector` |

## Outcome

Manage Fleet conditional-access connectors.

## Why this priority

Supports device compliance signals for conditional access, but requires external Fleet integration.

## Dependencies

SDK/version validation; endpoint domain base; mTLS.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Fleet infrastructure and device records.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/endpoint-devices/
