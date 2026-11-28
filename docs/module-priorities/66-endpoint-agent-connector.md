# 66 — `endpoint.agent_connector`

| Field | Value |
|---|---|
| Priority | `66` |
| Tier | `P4` |
| Impact | Low |
| Work | Large |
| Status | Deferred — enterprise/preview |
| Proposed FQCN | `charondb.authentik.endpoint.agent_connector` |

## Outcome

Manage Authentik Agent endpoint connectors.

## Why this priority

Configuration surface for endpoint-device integrations, but newer and enterprise-oriented.

## Dependencies

SDK upgrade validation; endpoint domain contract.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Device check-ins and enrollment operations.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/endpoint-devices/
