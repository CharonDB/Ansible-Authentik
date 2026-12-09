# AGENTS.md

## Project scope

This Ansible collection manages Authentik configuration for lab provisioning
and disaster recovery. Check `requirements.txt` for the pinned SDK version
when adding or changing API calls.

## Repository map

- `plugins/modules/` contains modules organized by API domain.
- `plugins/module_utils/` contains the shared client and module base class.
- Module documentation lives in a `.yml` file beside each module.
- `tests/unit/` contains pytest coverage.
- `tests/integration/targets/` contains live Authentik integration roles.

## Module conventions

- Use `plugins/modules/core/group.py` and `core/user.py` as examples for
  resource modules. Reuse shared module utilities where they fit.
- Preserve existing values for omitted options unless the module documents
  a default that it manages.
- Report `changed: false` when the desired state is already present.
- In check mode, report planned changes without submitting writes.

## Verification

- Run `.venv/bin/ruff check <changed-python-paths>` for Python changes.
- Run `.venv/bin/pytest tests/unit` for unit coverage.
- Run the relevant integration target against a development Authentik
  instance. Use unique fixture names and restore tenant-wide settings in
  an `always` block.
- Report which checks ran and which could not run. An integration pass
  alone does not establish production readiness.

## Documentation

Update the adjacent YAML documentation when module options, behavior, or
return values change. Update the domain README when adding a module.