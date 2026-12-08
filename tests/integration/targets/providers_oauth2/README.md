# OAuth2 Provider Integration Tests

This directory contains integration tests for the `charondb.authentik.providers_oauth2` module.

## Running the Tests

The integration tests require a running Authentik server. You can run them with:

```bash
# Using default server configuration (http://localhost:9000/api/v3)
ansible-test integration providers_oauth2 --local --venv

# Or with custom server URL and API token
export AUTHENTIK_SERVER_URL=http://your-authentik-server:9000/api/v3
export AUTHENTIK_API_TOKEN=your-api-token
ansible-test integration providers_oauth2 --local --venv
```

## Test Coverage

The integration tests cover:

1. **create.yml**: Creating OAuth2 providers
   - Verifies provider is created with correct attributes
   - Confirms response contains provider ID and details

2. **update.yml**: Updating OAuth2 providers
   - Tests idempotent updates (no changes when re-applying same config)
   - Tests actual updates with new values
   - Verifies changes are detected and applied

3. **check_mode.yml**: Check mode (dry-run) behavior
   - Verifies changes are detected in check mode
   - Confirms changes are not applied in check mode
   - Validates actual state remains unchanged

4. **delete.yml**: Deleting OAuth2 providers
   - Verifies provider is deleted
   - Confirms provider no longer exists

5. **validation.yml**: Edge cases and special scenarios
   - Tests provider creation with redirect URIs
   - Verifies redirect URIs are properly stored
   - Tests idempotency with redirect URIs (critical feature)

6. **cleanup.yml**: Test cleanup
   - Removes any test providers created during test runs

## Notes

- The tests are designed to be idempotent and self-cleaning
- The cleanup task runs in the `always` block to ensure cleanup even if tests fail
- Environment variables default to the standard Authentik development server if not provided
- All tests use assertions to verify expected behavior
