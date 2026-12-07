# 67 — `endpoint.agent_enrollment_token`

| Field | Value |
|---|---|
| Priority | `67` |
| Tier | `P4` |
| Impact | Low |
| Work | Medium |
| Status | Deferred — enterprise/preview |
| Proposed FQCN | `charondb.authentik.endpoint.agent_enrollment_token` |

## Outcome

Manage endpoint-agent enrollment tokens safely.

## Why this priority

Needed to enroll Authentik agents once connector management is supported.

## Dependencies

endpoint.agent_connector; secret policy.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

Viewing token keys in results.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/endpoint-devices/
