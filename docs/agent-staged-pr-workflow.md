# Agent Workflow: Human-Reviewable Staged PRs

The workflow is split into short, reviewable files under [`agent-workflow/`](agent-workflow/README.md).

## Start here

1. Read the [workflow index](agent-workflow/README.md).
2. Read the file for the single stage being assigned.
3. Apply the [shared review rules](agent-workflow/review-rules.md).
4. Follow the [PR lifecycle](agent-workflow/pr-lifecycle.md).
5. Dispatch work with the [agent task template](agent-workflow/agent-task-template.md).

## Stage files

- [Stage 0 — Resource contract](agent-workflow/stage-00-resource-contract.md)
- [Stage 1 — Shared lookup foundation](agent-workflow/stage-01-lookup-foundation.md)
- [Stage 2 — Domain lookup/read path](agent-workflow/stage-02-domain-lookup.md)
- [Stage 3 — Domain CRUD base](agent-workflow/stage-03-domain-crud-base.md)
- [Stage 4 — First concrete module](agent-workflow/stage-04-first-module.md)
- [Stage 5 — Second concrete module](agent-workflow/stage-05-second-module.md)
- [Stage 6 — Evidence-based base refactor](agent-workflow/stage-06-base-refactor.md)
- [Stage 7 — Remaining modules](agent-workflow/stage-07-remaining-modules.md)
- [Stage 8 — Non-CRUD operations](agent-workflow/stage-08-non-crud.md)

Each agent receives only the shared rules, PR lifecycle, approved contract, and its assigned stage file—not the entire workflow as one prompt.
