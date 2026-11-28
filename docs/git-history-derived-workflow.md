# Git-History-Derived Development Workflow

This workflow is based on the project’s existing commit history and keeps its useful iterative style while reducing rework.

## What the history shows

The collection evolved through this recurring sequence:

1. Scaffold a module or base.
2. Rework the shared base repeatedly as requirements become clearer.
3. Move lifecycle behavior into the base.
4. Add or repair imports and argument specifications.
5. Add tests after the base has stabilized.
6. Add documentation and examples.
7. Flesh out one concrete module.
8. Flesh out a second module.
9. Extract domain-specific shared behavior.

Examples from the history include:

- `Added base methods`
- `Arg spec rework`
- `Add resource ID and desired state`
- `Moved exec module to base class`
- `Stubbed create and update`
- `Add tests`
- `Flesh out user module`
- `Flesh out group module`
- `Add domain separation based on module domains`

The approach is fundamentally sound: build a real consumer, learn from it, then extract common behavior. The main source of churn is that tests, documentation, imports, and SDK details were often added after implementation rather than as part of each working slice.

## The improved workflow

```text
Inspect history and current code
        ↓
Inspect the generated SDK
        ↓
Write the resource contract
        ↓
Implement one tested read slice
        ↓
Implement one tested CRUD slice at a time
        ↓
Build the first concrete module
        ↓
Complete docs and collection registration
        ↓
Build a second concrete module
        ↓
Extract only proven shared behavior
        ↓
Run release gates and commit
```

## Phase 1: Orient

### 1. Start from a clean boundary

Before changing code:

```bash
git status --short
git log -10 --oneline
git diff --check
```

Identify unrelated working-tree changes before starting. Do not mix unrelated domains in one commit.

### 2. Inspect the existing pattern

Read:

- collection metadata and action groups;
- the closest existing module;
- its domain base;
- the generic base;
- relevant lookup plugins;
- their tests;
- current docs.

### 3. Inspect the generated SDK

Record exact values rather than guessing:

- API class and method names;
- list filter names;
- create keyword;
- partial-update keyword;
- resource model fields;
- request model fields;
- patched-request fields;
- SDK-required fields;
- sensitive fields;
- primary-key type.

Checkpoint: the resource contract can be filled in without unknown method or model names.

## Phase 2: Contract

Create or fill in a resource design document under `docs/`.

Define:

- Ansible FQCN and file path;
- resource identity;
- list/create/update/delete endpoints;
- SDK models and argument names;
- managed fields;
- create-only required fields;
- sensitive fields;
- normalization rules;
- lookup behavior;
- explicit non-goals.

Checkpoint: another contributor could implement the resource from the contract without reading the chat history.

## Phase 3: Read path first

### 1. Write one failing lookup test

Start with the smallest behavior:

```text
an exact identity match returns one resource
```

Run it and confirm it fails because the behavior is missing.

### 2. Implement only enough lookup behavior to pass

Add:

- endpoint dispatch;
- API-supported filtering;
- explicit exact matching;
- duplicate detection;
- JSON-safe serialization;
- client cleanup.

### 3. Add lookup edge cases one at a time

Use separate RED → GREEN cycles for:

- no match;
- duplicate exact matches;
- case handling;
- pagination;
- API errors;
- missing connection options.

Checkpoint: the lookup/read path proves the identity strategy before CRUD code depends on it.

## Phase 4: CRUD in vertical slices

Implement one lifecycle behavior at a time:

1. Desired-state construction.
2. Create.
3. No-change idempotence.
4. Partial update.
5. Delete.
6. Absent idempotence.
7. Create check mode.
8. Update check mode.
9. Sensitive-field redaction.
10. Error handling and cleanup.

For every behavior:

```text
write one failing test
→ run it and verify RED
→ implement the smallest change
→ run it and verify GREEN
→ refactor while green
```

Do not create one large implementation commit followed by a later `Add tests` commit. Each commit should leave its tests green.

## Phase 5: First concrete module

Build the simplest representative module against the domain base.

The concrete module should primarily declare:

- documentation;
- argument specification;
- generated request classes;
- endpoint prefix and keyword names;
- managed fields;
- create-required fields;
- sensitive fields.

If behavior is only needed by this module, keep it in the module. Do not generalize it yet.

Checkpoint: one complete module supports create, no-op, update, delete, absent no-op, and check mode.

## Phase 6: Complete the feature surface

Before considering the module finished, update in the same feature branch:

- `DOCUMENTATION`, `EXAMPLES`, and `RETURN`;
- action group in `meta/runtime.yml`;
- README module table and domain section;
- lookup documentation where applicable;
- unit tests;
- integration test or an explicit integration-test deferral.

This avoids the historical pattern of separate cleanup commits for imports, version numbers, examples, return docs, and README status.

## Phase 7: Validate the abstraction twice

Implement a second, meaningfully different module in the same domain.

Use it to discover which behavior is truly shared. Only then move duplicated behavior into the domain base.

Good extraction candidates:

- exact identity lookup;
- endpoint dispatch;
- request construction;
- create-only validation;
- JSON-safe serialization;
- secret redaction.

Keep these specific unless two consumers need them:

- provider-specific enums;
- metadata operations;
- synchronization actions;
- secret rotation policies;
- type-specific relationship resolution.

Checkpoint: the shared base contains no growing chain of provider-type conditionals.

## Phase 8: Verification gates

Run the strongest available gates:

```bash
# Focused test first
python -m pytest <focused-test> -q

# Related tests
python -m pytest <related-test-directory> -q

# Full suite where the environment supports it
python -m pytest tests/unit -q

# Syntax and whitespace
python -m py_compile <changed-python-files>
git diff --check

# Collection gates
ansible-doc <FQCN>
ansible-lint
ansible-galaxy collection build
```

Report environment-limited gates separately. A focused test passing is not the same as the full suite passing.

## Commit workflow

Commit completed green slices, not implementation stages that temporarily break the branch.

Recommended sequence:

```text
docs(provider): define provider CRUD contract
feat(provider): add exact provider lookup with tests
feat(provider): add provider create path with tests
feat(provider): add provider update and delete paths with tests
feat(provider): add oauth2 module with lifecycle tests
docs(provider): register and document oauth2 module
feat(provider): add microsoftentra module with tests
refactor(provider): extract behavior shared by oauth2 and microsoftentra
```

A commit should normally include:

- the behavior;
- its tests;
- directly related documentation or registration changes.

Avoid vague messages such as:

```text
More shit
bulk fix
Add pass
Rework
```

Prefer messages that identify the domain and completed behavior:

```text
feat(core): add idempotent group update
fix(lookup): close client after user query failure
refactor(provider): extract shared request dispatch
```

## Small-task checklist

Use this for each work session:

- [ ] Pick one behavior.
- [ ] Write one failing test.
- [ ] Run it and confirm the expected failure.
- [ ] Implement the smallest fix.
- [ ] Run the focused test.
- [ ] Run related tests.
- [ ] Run `git diff --check`.
- [ ] Review the diff for unrelated changes.
- [ ] Commit with a behavior-specific message.
- [ ] Stop or choose the next single behavior.

## Current application

The current users-lookup work fits this workflow as one read-path slice:

```text
shared lookup connection behavior
→ users lookup using the shared base
→ focused lookup tests
→ syntax and diff checks
```

Before committing it, keep the commit limited to:

```text
plugins/module_utils/authentik_lookup_module.py
plugins/lookup/users.py
tests/unit/plugins/lookup/test_users.py
```

The untracked design documents can be committed separately as a documentation contract change.
