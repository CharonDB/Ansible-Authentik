# Shared Review Rules

These rules apply to every stage PR.

## Scope budget

- One behavioral concern.
- One primary review question.
- One concrete module at most.
- Implementation and its tests stay together.
- No unrelated refactoring or formatting.
- No generated files.
- Prefer 6 or fewer changed files.
- Hard limit: 8 files without prior approval.
- Prefer 500 or fewer changed lines.
- Hard stop above 800 changed lines: propose a new split before publishing.
- PR description fits on one screen, excluding collapsed logs.

A one-commit PR can still be too large. Review size is the number of concepts the reviewer must validate.

## Human gate

Stage N+1 cannot begin until Stage N:

- has a PR;
- has completed required checks;
- has human approval;
- has resolved requested changes in the same PR;
- is merged;
- is present in the updated default branch.

If review changes the approved contract, amend the contract before continuing. Later agents must not silently reinterpret it.

## Reviewer checklist

- [ ] There is one primary review question.
- [ ] Every changed file is necessary for that question.
- [ ] Implementation and tests are together.
- [ ] Unrelated cleanup is absent.
- [ ] Behavior matches the approved contract.
- [ ] Secrets are protected.
- [ ] Verification results are explicit.
- [ ] The next stage has not started.

If the reviewer must reconstruct the design from unrelated changes, reject the scope and request a smaller PR.
