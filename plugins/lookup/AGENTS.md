# Lookup Plugins

## Project scope

Lookup plugins retrieve Authentik resources for use in playbooks. Check `requirements.txt` for the pinned SDK version when adding or changing API calls.

## Repository map

- `plugins/lookup/` contains lookup plugins organized by API domain.
- `plugins/module_utils/` contains the shared client and base lookup class.
- Lookup documentation lives in a `.yml` file beside each plugin.
- `tests/unit/plugins/lookup/` contains pytest coverage.
- `tests/integration/targets/` contains live Authentik integration roles.

## Lookup plugin conventions

- Extend `AuthentikLookupModule` from `plugins/module_utils/authentik_lookup_module.py`.
- Use the base class to handle server configuration, API authentication, and SSL verification.
- Implement `exec_lookup()` to execute the API call and return results.
- Use `self.get_option()` to access plugin options (defined in DOCUMENTATION).
- For filtering by name references (groups, roles), provide both `_by_name` and `_by_pk` options.
  - Use helper functions like `resolve_group_references()` to convert names to UUIDs when needed.
  - Merge resolved UUIDs into the `_by_pk` parameter.
- Return raw API response objects; Ansible handles serialization.
- Document all query parameters in the DOCUMENTATION string.

## Verification

- Run `.venv/bin/ruff check <changed-python-paths>` for Python changes.
- Run `.venv/bin/pytest tests/unit/plugins/lookup` for unit coverage.
- Run the relevant integration target against a development Authentik instance.
  - Use unique fixture names and restore tenant-wide settings in an `always` block.
- Report which checks ran and which could not run. An integration pass alone does not establish production readiness.

## Documentation

Update the adjacent YAML documentation (`.yml` file) when plugin options, behavior, or return values change. Update the domain README when adding a new lookup plugin.
