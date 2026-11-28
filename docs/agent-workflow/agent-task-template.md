# Agent Stage Task Template

Give an agent one filled-in copy of this template.

```markdown
Execute Stage `<N — name>` for `<domain.resource>`.

## Approved dependency
- Previous stage PR: `<merged PR URL or none>`
- Contract PR: `<merged PR URL>`

## Contract
- Identity: `<field>`
- SDK methods/models: `<exact approved values>`
- Managed fields: `<fields>`
- Sensitive fields: `<fields or none>`
- Non-goals: `<exclusions>`

## Stage scope
- Primary review question: `<one question>`
- Allowed files: `<paths>`
- Required behavior: `<short list>`
- Required tests: `<short list>`

## Review budget
- Maximum files: `8`
- Preferred changed lines: `500`
- Hard stop above changed lines: `800`

## Delivery
- Start from updated `main` after the previous PR is merged.
- Follow the stage file under `docs/agent-workflow/`.
- Use vertical TDD.
- Run focused, related, syntax, and diff checks.
- Push one stage branch.
- Open one draft PR targeting `main`.
- Mark ready only after verification passes.
- Verify and return the PR URL and check state.
- Do not merge.
- Do not begin the next stage.
```

## Required agent handoff

```markdown
## Completed
- <behavior>
- <files>

## Verified
- `<command>` — <result>

## Limited or deferred
- <gate and reason, or none>

## Git and PR
- Commit: `<hash>`
- PR: `<verified URL>`
- State/checks: `<state>`
- Merge: `not merged — awaiting human review`
- Next stage: `<name — not started>`
- Unrelated changes left untouched: `<files or none>`
```
