# Stage 1 — Shared Lookup Foundation

This stage is optional. Skip it when a suitable shared lookup base already exists.

## Goal

Provide domain-neutral connection, cleanup, error, and serialization behavior.

## Allowed files

```text
plugins/module_utils/authentik_lookup_module.py
tests/unit/plugins/module_utils/test_authentik_lookup_module.py
```

One small test-support file is allowed when required.

## Required behavior

- Connection-option validation.
- Client construction.
- Guaranteed cleanup on success and failure.
- JSON-safe SDK serialization.
- Response-list extraction.
- Errors that do not expose tokens or credentials.

## Review question

> Is this foundation domain-neutral and safe for every lookup plugin?

## Excluded

- Provider, user, or group endpoint calls.
- Concrete lookup options.
- CRUD behavior.
- Unrelated lookup refactors.

## Required tests

- Missing connection values.
- Client arguments.
- Serialization of UUIDs and SDK objects.
- Empty and paginated response extraction.
- Cleanup after success and API failure.
- Secret-free errors.

## PR title

```text
feat(lookup): add shared Authentik lookup foundation
```

## Exit condition

The foundation PR is approved and merged. Concrete lookups can consume it in Stage 2.
