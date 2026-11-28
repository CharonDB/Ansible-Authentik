# Stage 3 — Domain CRUD Base

Use this stage when multiple concrete modules will share lifecycle behavior.

## Goal

Introduce the minimum shared CRUD contract, tested with dummy models and API methods.

## Allowed files

```text
plugins/module_utils/authentik_<domain>_domain_module.py
tests/unit/plugins/module_utils/test_authentik_<domain>_domain_module.py
```

## Required behavior

Only include behavior approved in Stage 0:

- Existing-resource lookup.
- Desired-state construction.
- Create dispatch.
- Create-only required-field validation.
- Partial-update dispatch.
- Delete dispatch.
- Sensitive-field redaction.

Prefer declarative class configuration:

```python
API_PREFIX
NAME_FILTER
REQUEST_CLASS
PATCHED_REQUEST_CLASS
CREATE_ARGUMENT
PATCH_ARGUMENT
MANAGED_FIELDS
CREATE_REQUIRED_FIELDS
SENSITIVE_FIELDS
```

## Review question

> Is the base minimal, declarative, and free from resource-type conditionals?

## Excluded

- Concrete modules.
- Endpoint-specific enums.
- Metadata, previews, synchronization, or `used_by`.
- Untested extension points.

## Required tests

- Exact, absent, and duplicate lookup.
- Desired-state omission of unmanaged or `None` fields.
- Create and missing create-required fields.
- Patch using the current primary key.
- Delete using the current primary key.
- Sensitive-field redaction.

## PR title

```text
feat(<domain>): add shared CRUD domain base
```

## Exit condition

The base PR is approved and merged. Stage 4 must validate it with a real SDK model.
