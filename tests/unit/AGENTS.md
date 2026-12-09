# Unit tests

- Mirror plugin paths under `tests/unit/plugins/` for module and utility tests.
- Keep unit tests independent of a live Authentik server. Reuse shared fixtures
  from `tests/unit/conftest.py`, including `mock_api`, `mock_response`, and
  `mock_error`, where they fit.
- When using the shared response loader, store response JSON under
  `fixtures/<operation>/` and update `response_registry.json` if automatic model
  resolution needs a new entry.
- Test observable behavior. For resource modules, cover changes, repeat runs,
  check mode without writes, and API errors where relevant.
- Run `.venv/bin/pytest tests/unit/<affected-path>` from the collection root.
