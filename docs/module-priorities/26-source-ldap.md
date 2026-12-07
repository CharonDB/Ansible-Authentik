# 26 — `source.ldap`

| Field | Value |
|---|---|
| Priority | `26` |
| Tier | `P2` |
| Impact | Very high |
| Work | Large |
| Status | Planned |
| Proposed FQCN | `charondb.authentik.source.ldap` |

## Outcome

Manage LDAP/Active Directory sources.

## Why this priority

High-impact directory import and synchronization path.

## Dependencies

Source base; flows; LDAP mappings; secret handling.

## Stage 0 decisions

- Confirm the final FQCN and file path.
- Confirm identity and exact lookup behavior.
- Inspect the installed SDK methods, request models, and argument names.
- Confirm managed, create-required, read-only, and sensitive fields.
- Decide normalization and secret-update semantics.

## Out of scope

LDAP server provisioning.

## Delivery

One module per human-reviewed PR. Follow [`../agent-workflow/README.md`](../agent-workflow/README.md), beginning with Stage 0 and using Stage 4 or Stage 7 for implementation.

## Reference

- https://docs.goauthentik.io/users-sources/sources/
