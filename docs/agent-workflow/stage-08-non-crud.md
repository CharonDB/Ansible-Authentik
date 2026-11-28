# Stage 8 — Non-CRUD Operations

Begin only after the relevant CRUD module is stable.

## Goal

Add one non-CRUD operation family without complicating declarative resource semantics.

Examples:

- Metadata import or export.
- Preview endpoints.
- Synchronization status or trigger.
- `used_by` traversal.
- Setup URLs.

## Scope rule

One operation family per PR. Prefer a separate lookup or module when the operation is imperative or read-only.

## Design decision

Choose the Ansible plugin type before implementation:

| Operation | Likely form |
|---|---|
| Read metadata/status/URLs | Lookup plugin |
| Trigger synchronization/import | Dedicated action module |
| Persistent desired state | Existing CRUD module only if genuinely declarative |

## Review question

> Is this operation modeled with the correct plugin type and kept separate from declarative CRUD semantics?

## Excluded

- Multiple operation families.
- CRUD refactoring.
- Additional resource modules.

## Required tests

- Operation-specific request mapping.
- Return shape.
- Check-mode behavior where meaningful.
- API error and cleanup behavior.
- No mutation for read-only lookups.

## PR title

```text
feat(<domain>): add <operation> support
```

## Exit condition

The operation PR is approved and merged. Additional operation families repeat Stage 8 separately.
