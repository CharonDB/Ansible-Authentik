# Stage 5 — Second Concrete Module

Use this stage for domains intended to support multiple resource types.

## Goal

Test the domain base with a meaningfully different SDK model, filter, required-field set, or secret policy.

For providers:

```text
first:  provider.oauth2
second: provider.microsoftentra
```

## Allowed files

```text
plugins/modules/<domain>/<second-resource>.py
tests/unit/plugins/modules/<domain>/test_<second-resource>.py
meta/runtime.yml
README.md
```

## Required behavior

Use the complete lifecycle requirements from [Stage 4](stage-04-first-module.md).

## Review question

> Does the existing base support this different module without type-specific branching or accidental behavior changes?

## Excluded

- Additional concrete modules.
- Broad base refactoring.
- Non-CRUD operations.

If the module exposes a genuine base limitation, keep the smallest required workaround local. Record the duplication as evidence for Stage 6 rather than redesigning the base inside this PR.

## PR title

```text
feat(<domain>): add <second-resource> module
```

## Exit condition

The second module PR is approved and merged. Decide whether Stage 6 has evidence to proceed or should be skipped.
