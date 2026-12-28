# Agent Staged PR Workflow

Each stage is a separate, human-reviewable PR.

```text
stage → branch → scoped PR → human review → merge → next stage
```

Agents may push their stage branch and open one PR. They must not merge or begin the next stage.

## Stages

| Stage | Deliverable | Required? |
|---|---|---|
| [0](stage-00-resource-contract.md) | Resource contract | Yes |
| [1](stage-01-lookup-foundation.md) | Shared lookup foundation | If missing |
| [2](stage-02-domain-lookup.md) | Domain lookup/read path | When lookup is in scope |
| [3](stage-03-domain-crud-base.md) | Domain CRUD base | When shared base is needed |
| [4](stage-04-first-module.md) | First concrete module | Yes |
| [5](stage-05-second-module.md) | Second contrasting module | For multi-resource domains |
| [6](stage-06-base-refactor.md) | Evidence-based base refactor | Only if justified |
| [7](stage-07-remaining-modules.md) | One remaining module per PR | As needed |
| [8](stage-08-non-crud.md) | One non-CRUD operation family | After CRUD |

## Shared rules

- [Review limits and human gate](review-rules.md)
- [PR lifecycle and verification](pr-lifecycle.md)
- [Agent task template](agent-task-template.md)
- [CRUD resource design template](../crud-resource-design-template.md)

## Progress tracker

Copy this table into the resource contract and update it after merges:

```markdown
| Stage | PR | Status |
|---|---|---|
| 0 — Contract | | pending |
| 1 — Lookup foundation | | pending/skipped |
| 2 — Domain lookup | | pending/skipped |
| 3 — CRUD base | | pending/skipped |
| 4 — First module | | pending |
| 5 — Second module | | pending/skipped |
| 6 — Base refactor | | pending/skipped |
| 7 — Remaining modules | | pending/skipped |
| 8 — Non-CRUD operations | | pending/skipped |
```

A stage becomes `complete` only after its PR is human-approved and merged.
