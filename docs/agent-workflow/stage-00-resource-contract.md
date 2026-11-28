# Stage 0 — Resource Contract

## Goal

Agree on what will be built before reviewing code.

## Allowed files

```text
docs/contracts/<domain>-<resource>.md
```

## Required contract table

| Item | Decision |
|---|---|
| FQCN | Exact Ansible name |
| File | Exact module path |
| Identity | name, slug, UUID, or integer ID |
| API class | Generated API class |
| List method/filter | Exact method and keyword |
| Create method/keyword | Exact method and request keyword |
| Patch method/keyword | Exact method and request keyword |
| Delete method/identifier | Exact method and identifier keyword |
| SDK models | Resource, request, patched request |
| Create-required fields | Exact list |
| Managed fields | Exact list |
| Sensitive fields | Exact list |
| Normalization | UUIDs, lists, enums, durations, defaults |
| Non-goals | Explicit exclusions |

Add a short test matrix and unresolved decisions. Target 150 lines or fewer.

## Evidence

Inspect the installed SDK signatures and `model_fields`. List the inspection command in the PR.

## Review question

> Are the identity, API contract, field scope, and secret policy correct?

## Excluded

- Production code.
- Test scaffolding.
- Generic abstractions.
- Unrelated documentation.

## PR title

```text
docs(<domain>): define <resource> contract
```

## Exit condition

The contract PR is approved and merged. Stage 1, 2, or 3 may then begin according to the contract.
