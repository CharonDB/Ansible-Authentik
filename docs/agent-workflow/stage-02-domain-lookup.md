# Stage 2 — Domain Lookup / Read Path

Use this stage when the resource needs a lookup plugin.

## Goal

Prove identity, filtering, pagination, serialization, and returned IDs before CRUD depends on them.

## Allowed files

```text
plugins/lookup/<plural-resource>.py
tests/unit/plugins/lookup/test_<plural-resource>.py
```

Lookup documentation may remain inside the plugin.

## Required behavior

- API-supported filters.
- Exact identity comparison.
- No-match behavior.
- Duplicate handling where uniqueness is required.
- Pagination before client-side filtering.
- JSON-safe output.
- API error handling and cleanup.
- Correct Ansible lookup return shape.

## Review question

> Does this lookup return the intended resource without false matches or first-page omissions?

## Excluded

- Resource mutation.
- CRUD domain bases.
- Multiple lookup plugins.
- Broad shared-base refactoring.

## Required tests

- No filters.
- Exact match and partial-match rejection.
- No match.
- Duplicate match when relevant.
- Match on a later page.
- Explicit page behavior.
- API errors and cleanup.
- JSON-safe result shape.

## PR title

```text
feat(<domain>): add <resources> lookup
```

## Exit condition

The lookup PR is approved and merged. Its identity behavior is the reference for later CRUD stages.
