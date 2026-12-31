# Lookup unit tests

Add a test class under the matching domain, for example
`core/test_user_lookup.py`. Inherit from `BaseLookupTests` and set
`MODULE` to the plugin module, `DOMAIN` to the client attribute and
`API_CLASS` to the SDK class for that attribute.

Use `mock_response(self.api, operation)` to load a response, then call
`self.run_lookup(terms, **options)`. It returns the complete Ansible result,
including the outer list. Check the result and the exact calls to `self.api`.
Use `self.assert_invalid(terms, **options)` for inputs that must fail before
any API request.

## Shared tests

Add the applicable mixins after `BaseLookupTests`. Each lives in its own file
under `mixin/` and is exported by `mixin/__init__.py`.

- `LookupErrorMixin` checks HTTP and unexpected SDK failures, redaction and
  client cleanup. Set `ERROR_OPERATION` to the SDK method that should fail.
  Set `ERROR_TERMS` or `ERROR_OPTIONS` when needed to reach that method.
- `LookupValidationMixin` uses an `invalid_lookup` fixture returning
  `(terms, options)`. Parametrize the fixture for multiple invalid inputs.
  Set `VALIDATION_MESSAGE` to check a specific error pattern.
- `LookupFilterMixin` uses a `lookup_filters` fixture returning
  `(terms, options, expected_sdk_kwargs)`. Set `LIST_OPERATION` and provide an
  empty response fixture. Keep result filtering assertions in the plugin tests.
- `LookupPaginationMixin` needs `LIST_OPERATION` and standard and empty
  responses. Override `check_page_results` for plugin-specific serialization
  checks such as secret removal.

Connection and documentation tests discover plugins automatically and use
Ansible's loader. Shared client lifecycle tests live in `test_lookup_errors.py`.

Run `.venv/bin/pytest tests/unit/plugins/lookup` from the collection root.
