# Shared module utilities

- Keep SDK configuration and API access in `authentik_client.py`. Keep the
  shared module lifecycle and result serialization in `authentik_base_module.py`.
- Follow the existing collection import and local fallback patterns so
  utilities work with installed modules and repository tests.
- Check callers across modules and lookups before changing a shared signature
  or behavior. Preserve documented error handling and JSON-safe results.
- Verify shared changes with the affected tests under
  `tests/unit/plugins/module_utils/` and tests for the callers that rely on them.
