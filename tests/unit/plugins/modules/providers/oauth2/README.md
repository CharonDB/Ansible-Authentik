# OAuth2 Provider Module Integration Tests

Comprehensive integration tests for the Authentik OAuth2 provider Ansible module.

## Test Files

### test_oauth2.py
Core integration tests covering basic CRUD operations and idempotency.

**Test Classes:**
- `TestOAuth2Create` - Creation with minimum and optional fields, validation failures
- `TestOAuth2Update` - Updating existing providers with various field combinations
- `TestOAuth2Delete` - Deletion of existing and non-existent providers
- `TestOAuth2Idempotency` - Idempotent operation verification
- `TestOAuth2ErrorHandling` - Error scenarios and graceful failure handling
- `TestOAuth2CheckMode` - Check mode verification without making actual changes

**Key Tests:**
- Creating OAuth2 providers with minimum required fields (authorization_flow, invalidation_flow)
- Creating providers with all optional fields (client credentials, URIs, token validity, etc.)
- Updating individual fields and multiple fields at once
- Verifying changes are only reported when state differs from current
- Handling of missing flows and duplicate provider names
- Check mode simulation without actual API calls

### test_oauth2_validation.py
Parameter validation and configuration-specific tests.

**Test Classes:**
- `TestOAuth2Validation` - Parameter value validation (client_type, logout_method, sub_mode, issuer_mode, state)
- `TestOAuth2RedirectURIHandling` - Redirect URI processing and STRICT matching mode
- `TestOAuth2FlowResolution` - Flow slug/UUID resolution
- `TestOAuth2TokenValidity` - Token validity duration settings
- `TestOAuth2SubjectsAndIssuers` - Subject mode and issuer mode configurations

**Key Tests:**
- Validation of enum fields (client_type, logout_method, sub_mode, issuer_mode, state)
- Handling empty and multiple redirect URIs
- Resolving flows by slug or UUID
- Setting various token validity durations (access code, access token, refresh token)
- Subject identifier modes (hashed_user_id, user_username, user_email, user_upn)
- Issuer modes (per_provider, global)

### test_oauth2_advanced.py
Advanced configuration tests for signing/encryption keys, property mappings, and federation.

**Test Classes:**
- `TestOAuth2SigningAndEncryption` - JWT signing and encryption key handling
- `TestOAuth2PropertyMappings` - Property mapping configuration
- `TestOAuth2JWTFederation` - JWT federation sources and providers
- `TestOAuth2IDTokenClaims` - ID token claims inclusion

**Key Tests:**
- Setting signing keys and encryption keys by UUID
- Configuring property mappings (single, multiple, clearing)
- Setting JWT federation sources and providers
- Including/excluding claims in ID token

## Test Coverage

The test suite covers approximately 42 test cases organized into:
- **CRUD Operations**: Create, read, update, delete
- **Idempotency**: No-op updates with same values
- **Validation**: Parameter type and value validation
- **Error Handling**: Missing required fields, invalid flows, duplicate names
- **Configuration**: All major provider configuration options
- **Flow Resolution**: Flow name/UUID handling
- **Token Settings**: Access codes, tokens, refresh, thresholds
- **Subject/Issuer**: Subject modes and issuer configurations
- **Advanced Features**: Keys, mappings, federation, ID token claims
- **Check Mode**: Dry-run operations

## Running the Tests

```bash
# Run all OAuth2 tests
pytest tests/unit/plugins/modules/providers/oauth2/ -v

# Run a specific test class
pytest tests/unit/plugins/modules/providers/oauth2/test_oauth2.py::TestOAuth2Create -v

# Run a specific test
pytest tests/unit/plugins/modules/providers/oauth2/test_oauth2.py::TestOAuth2Create::test_create_with_minimum_required_fields -v

# Run with coverage
pytest tests/unit/plugins/modules/providers/oauth2/ --cov=plugins.modules.providers.oauth2 --cov-report=html
```

## Test Fixtures

The tests use mocked API responses defined in fixture files:

- `tests/unit/fixtures/providers_oauth2_list/200.json` - Provider list response
- `tests/unit/fixtures/providers_oauth2_list/200_empty.json` - Empty provider list
- `tests/unit/fixtures/providers_oauth2_create/201.json` - Provider creation response
- `tests/unit/fixtures/providers_oauth2_partial_update/200.json` - Partial update response
- `tests/unit/fixtures/flows_instances_list/200.json` - Flow list response
- `tests/unit/fixtures/flows_instances_list/200_empty.json` - Empty flow list

## Conftest Fixtures

- `providers_sdk` - Mock ProvidersApi and AuthentikClient
- `run_oauth2` - Runs the module with arguments and captures results
- `oauth2_providers` - Pre-configured list of OAuth2 providers
- `flows` - Pre-configured flow objects

## Key Features Tested

✅ Creating OAuth2 providers
✅ Updating provider configuration
✅ Deleting providers
✅ Parameter validation
✅ Flow resolution (slug/UUID)
✅ Redirect URI handling
✅ Token validity configuration
✅ Subject and issuer modes
✅ Signing and encryption keys
✅ Property mappings
✅ JWT federation
✅ ID token claims
✅ Idempotent operations
✅ Error handling and validation
✅ Check mode support
