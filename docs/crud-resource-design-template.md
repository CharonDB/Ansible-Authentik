# CRUD Resource Design Template

Copy this file when designing a new Authentik CRUD resource.

## Identity

- **Resource:**
- **Ansible module:**
- **Module file:**
- **API section:**
- **Identity field:**
- **Lookup plugin:**
- **Action group:**

## Authentik SDK contract

- **Resource model:**
- **Create request model:**
- **Patched request model:**
- **List method:**
- **Retrieve method:**
- **Create method:**
- **Partial-update method:**
- **Destroy method:**
- **List filter used for identity:**
- **Create request argument name:**
- **Patch request argument name:**

## Fields

### Always required

- [ ] Identity field

### Required only when creating

- [ ]

### Managed fields

- [ ]

### Sensitive or write-only fields

- [ ]

### Read-only fields

- [ ] Primary key

### Fields requiring normalization

- [ ] UUIDs
- [ ] Lists
- [ ] Enums
- [ ] Durations
- [ ] API-generated defaults

## Shared base behavior

- [ ] Existing resource lookup
- [ ] Exact-match handling
- [ ] Duplicate-match handling
- [ ] Desired-state construction
- [ ] Create
- [ ] Partial update
- [ ] Delete
- [ ] Check mode
- [ ] Serialization
- [ ] Sensitive-field redaction

Document any behavior that cannot use the domain base:

```text
None yet.
```

## Lookup behavior

- **Lookup name:**
- **Returns:** list / single object
- **Supported API filters:**
- **Client-side filters:**
- **Pagination behavior:**
- **Empty-result behavior:**
- **Duplicate-result behavior:**

## Secret behavior

- **Can the API return the current value?** yes / no / unknown
- **Default update policy:**
- **How is idempotence preserved?**
- **Which fields use `no_log`?**
- **Which fields are removed from module results?**

## Scope

### In scope

- [ ] Full CRUD
- [ ] Check mode
- [ ] Idempotence
- [ ] Lookup/read path
- [ ] Documentation
- [ ] Unit tests

### Out of scope

- [ ] Non-CRUD actions
- [ ] Metadata import/export
- [ ] Synchronization commands
- [ ] Preview endpoints
- [ ] `used_by` queries
- [ ] Name-to-UUID resolution not required by this resource

## Test slices

Implement one slice at a time using RED → GREEN → REFACTOR.

- [ ] Exact lookup match
- [ ] No lookup match
- [ ] Duplicate lookup match
- [ ] Create
- [ ] Missing create-required fields
- [ ] No-change idempotence
- [ ] Partial update
- [ ] Delete
- [ ] Absent idempotence
- [ ] Check-mode create
- [ ] Check-mode update
- [ ] Secret redaction
- [ ] API error handling
- [ ] Serialization of UUIDs and SDK objects

## Verification

- [ ] Focused unit tests pass
- [ ] Full unit suite passes
- [ ] `ansible-doc` renders
- [ ] `ansible-lint` reports no new findings
- [ ] Collection build succeeds
- [ ] README updated
- [ ] Action group updated
- [ ] Integration behavior verified or explicitly deferred

## Handoff

- **Changed files:**
- **Tests run:**
- **Decisions made:**
- **Known limitations:**
- **Follow-up tasks:**
