# 61 — `stage.mtls`

| Field | Value |
|---|---|
| Priority | `61` |
| Tier | `P4` |
| Impact | Low–medium |
| Work | Large |
| Status | Planned — enterprise |
| Proposed FQCN | `charondb.authentik.stage.mtls` |

## Outcome

Manage mutual-TLS stages.

## Why this priority

Useful for certificate-based authentication and conditional access.

## Dependencies

Stage base; certificate trust configuration; enterprise license.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Client certificate issuance.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/add-secure-apps/flows-stages/stages/
