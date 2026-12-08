"""Tests for OAuth2 provider module with signing and encryption keys."""
from uuid import UUID

import pytest


PROVIDER_NAME = "test-oauth2"
SERVER_URL = "https://authentik.example.invalid/api/v3"
AUTHORIZATION_FLOW_UUID = "00000000-0000-4000-8000-000000000001"
INVALIDATION_FLOW_UUID = "00000000-0000-4000-8000-000000000003"
SIGNING_KEY_UUID = "00000000-0000-4000-8000-000000000010"
ENCRYPTION_KEY_UUID = "00000000-0000-4000-8000-000000000011"


class TestOAuth2SigningAndEncryption:
    """Test signing key and encryption key handling."""

    def test_set_signing_key_by_uuid(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set signing key using UUID."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.signing_key = UUID(SIGNING_KEY_UUID)
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            signing_key=SIGNING_KEY_UUID,
        )

        assert result["changed"] is True

    def test_set_encryption_key_by_uuid(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set encryption key using UUID."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.encryption_key = UUID(ENCRYPTION_KEY_UUID)
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            encryption_key=ENCRYPTION_KEY_UUID,
        )

        assert result["changed"] is True

    def test_set_both_signing_and_encryption_keys(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set both signing and encryption keys."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.signing_key = UUID(SIGNING_KEY_UUID)
        updated.encryption_key = UUID(ENCRYPTION_KEY_UUID)
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            signing_key=SIGNING_KEY_UUID,
            encryption_key=ENCRYPTION_KEY_UUID,
        )

        assert result["changed"] is True


class TestOAuth2PropertyMappings:
    """Test property mappings handling."""

    def test_set_single_property_mapping(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set a single property mapping by UUID."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        mapping_uuid = "00000000-0000-4000-8000-000000000020"
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.property_mappings = [UUID(mapping_uuid)]
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            property_mappings=[mapping_uuid],
        )

        assert result["changed"] is True

    def test_set_multiple_property_mappings(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set multiple property mappings."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        mapping_uuids = [
            "00000000-0000-4000-8000-000000000020",
            "00000000-0000-4000-8000-000000000021",
            "00000000-0000-4000-8000-000000000022",
        ]
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.property_mappings = [UUID(uuid) for uuid in mapping_uuids]
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            property_mappings=mapping_uuids,
        )

        assert result["changed"] is True

    def test_clear_property_mappings(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Clear property mappings by passing empty list."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        # Simulate current having some mappings
        current.property_mappings = [UUID("00000000-0000-4000-8000-000000000020")]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.property_mappings = []
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            property_mappings=[],
        )

        assert result["changed"] is True


class TestOAuth2JWTFederation:
    """Test JWT federation settings."""

    def test_set_jwt_federation_sources(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set JWT federation sources."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        source_uuids = [
            "00000000-0000-4000-8000-000000000030",
            "00000000-0000-4000-8000-000000000031",
        ]
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.jwt_federation_sources = [UUID(uuid) for uuid in source_uuids]
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            jwt_federation_sources=source_uuids,
        )

        assert result["changed"] is True

    def test_set_jwt_federation_providers(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set JWT federation providers by ID."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        provider_ids = [1, 2, 3]
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.jwt_federation_providers = provider_ids
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            jwt_federation_providers=provider_ids,
        )

        assert result["changed"] is True

    def test_set_both_jwt_federation_sources_and_providers(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set both JWT federation sources and providers."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        source_uuids = [
            "00000000-0000-4000-8000-000000000030",
            "00000000-0000-4000-8000-000000000031",
        ]
        provider_ids = [1, 2]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.jwt_federation_sources = [UUID(uuid) for uuid in source_uuids]
        updated.jwt_federation_providers = provider_ids
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            jwt_federation_sources=source_uuids,
            jwt_federation_providers=provider_ids,
        )

        assert result["changed"] is True


class TestOAuth2IDTokenClaims:
    """Test ID token claims configuration."""

    def test_include_claims_in_id_token_true(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Enable including claims in ID token."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.include_claims_in_id_token = True
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            include_claims_in_id_token=True,
        )

        assert result["changed"] is True

    def test_include_claims_in_id_token_false(run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Disable including claims in ID token."""
        api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        # Simulate current having claims enabled
        current.include_claims_in_id_token = True
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.include_claims_in_id_token = False
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            include_claims_in_id_token=False,
        )

        assert result["changed"] is True
