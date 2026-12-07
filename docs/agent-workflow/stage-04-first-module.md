# Stage 4 — First Concrete Module

## Goal

Deliver one complete resource and validate the domain base against a real generated SDK model.

## Allowed files

Normally:

```text
plugins/modules/<domain>/<resource>.py
tests/unit/plugins/modules/<domain>/test_<resource>.py
meta/runtime.yml
README.md
```

A material contract change requires a contract-amendment PR first.

## Required behavior

- Create.
- No-change idempotence.
- Partial update.
- Delete.
- Absent idempotence.
- Create and update check mode.
- Sensitive argument protection and output redaction.
- `DOCUMENTATION`, `EXAMPLES`, and `RETURN`.
- Action-group and README registration.

The public module must provide complete lifecycle semantics. If the field scope is too large, reduce the approved managed fields rather than shipping “create now, update later.”

## Review question

> Does this module implement the approved contract correctly and idempotently?

## Excluded

- A second concrete module.
- Unrelated base refactoring.
- Non-CRUD actions.
- Broad README changes.

## Required tests

Cover every required behavior above plus API errors and secret handling.

## PR title

```text
feat(<domain>): add <resource> module
```

## Exit condition

The module PR is approved and merged. For multi-resource domains, proceed to Stage 5.
