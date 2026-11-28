# PR Lifecycle for Every Stage

## 1. Start after the previous merge

```bash
git fetch origin
git checkout main
git pull --ff-only origin main
git checkout -b <type>/<domain>-<stage-description>
```

Default policy is serial PRs. Do not branch from an unmerged stage.

## 2. Implement with vertical TDD

For each behavior:

```text
write one failing test
→ verify RED
→ implement the smallest change
→ verify GREEN
→ refactor while green
```

## 3. Run gates

```bash
python -m pytest <focused-tests> -q
python -m pytest <related-test-area> -q
python -m py_compile <changed-python-files>
git diff --check
```

Run when supported:

```bash
python -m pytest tests/unit -q
ansible-doc <FQCN>
ansible-doc -t lookup <lookup-FQCN>
ansible-lint
ansible-galaxy collection build
```

Report unavailable gates accurately.

## 4. Check review size

```bash
git diff --stat origin/main...HEAD
git diff --name-only origin/main...HEAD
```

If the PR exceeds the limits in [review-rules.md](review-rules.md), stop and propose a new split.

## 5. Open the PR

```bash
git push -u origin HEAD
gh pr create --draft --base main --title "<title>" --body-file <body-file>
gh pr ready
gh pr view --json number,url,state,isDraft,headRefName,baseRefName
gh pr checks
```

Only run `gh pr ready` after the stage gates pass.

## 6. Stop

Return the verified PR URL and check state. Do not merge, create a dependent branch, or start the next stage.

Requested changes stay in this PR. After fixes, re-run gates and verify:

```bash
gh pr checks
gh pr view --json url,state,isDraft,reviewDecision
```

## Compact PR body

```markdown
## Stage
`<N — stage name>`

## Purpose
- <one or two bullets>

## In scope
- <behavior>

## Out of scope
- <explicit exclusion>

## Review question
**<one question>**

## Files
- `<path>` — <reason>

## Verification
- `<command>` — <result>

## Dependency
- Previous stage: <merged PR URL or none>
- Next stage after merge: <name only>
```
