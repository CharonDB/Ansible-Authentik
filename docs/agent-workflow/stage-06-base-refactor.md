# Stage 6 — Evidence-Based Base Refactor

This stage is conditional. Skip it when the first two modules fit cleanly.

## Goal

Extract behavior proven common by two real consumers.

## Allowed files

- The domain base and its tests.
- The first two concrete modules and their tests only where needed to consume the refactor.

## Required evidence

The PR description must identify:

1. The duplicated or awkward behavior in module one.
2. The same behavior in module two.
3. The smaller shared contract.
4. Proof that public module behavior does not change.

## Review question

> Is this abstraction proven by two consumers, and does it reduce complexity without hiding endpoint differences?

## Excluded

- New concrete modules.
- Public argument changes.
- Speculative extension points.
- Generalization for hypothetical future resources.

## Required tests

- Domain-base tests for extracted behavior.
- Existing tests for both consumers.
- No public-result or desired-state regressions.

## PR title

```text
refactor(<domain>): extract shared <behavior>
```

## Exit condition

The refactor PR is approved and merged, or the stage is explicitly marked skipped. Remaining modules can then proceed one at a time.
