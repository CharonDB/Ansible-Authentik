# Stage 7 — Remaining Modules

## Goal

Expand domain coverage after the shared behavior has been validated.

## Rule

One module per branch and PR. Each module follows [Stage 4](stage-04-first-module.md).

Example provider order:

```text
provider.ldap
provider.saml
provider.scim
provider.proxy
provider.radius
provider.rac
provider.wsfederation
provider.ssf
provider.googleworkspace
```

The order can change, but the one-module-per-PR rule cannot.

## Allowed files

```text
plugins/modules/<domain>/<resource>.py
tests/unit/plugins/modules/<domain>/test_<resource>.py
meta/runtime.yml
README.md
```

## Review question

> Does this one module map its generated SDK contract correctly without changing existing modules?

## Excluded

- Multiple modules.
- Domain-base redesign.
- Unrelated cleanup.
- Non-CRUD endpoint families.

If a new type exposes a base limitation, do not bury a redesign in the module PR. Keep the smallest safe behavior local and propose a separate evidence-based refactor.

## PR title

```text
feat(<domain>): add <resource> module
```

## Exit condition

The individual module PR is approved and merged. Repeat Stage 7 for the next module.
