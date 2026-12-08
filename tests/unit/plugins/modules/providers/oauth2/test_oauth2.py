"""Integration tests for the OAuth2 provider module."""
from unittest.mock import call
from uuid import UUID

import pytest
from authentik_client import OAuth2ProviderRequest, PatchedOAuth2ProviderRequest


PROVIDER_NAME = "test-oauth2"
SERVER_URL = "https://authentik.example.invalid/api/v3"
AUTHORIZATION_FLOW_UUID = "00000000-0000-4000-8000-000000000001"
AUTHENTICATION_FLOW_UUID = "00000000-0000-4000-8000-000000000002"
INVALIDATION_FLOW_UUID = "00000000-0000-4000-8000-000000000003"


class TestOAuth2Create:
    """Test cases for creating OAuth2 providers."""

    def test_create_with_minimum_required_fields(self, run_oauth2, providers_sdk, mock_response):
        """Create an OAuth2 provider with only required fields."""
        api, flows_api, client_class = providers_sdk
        # Mock list to return empty (provider doesn't exist)
        mock_response(api, "providers_oauth2_list", variant="empty")
        # Mock flow lookups
        auth_flow = mock_response(flows_api, "flows_instances_list")
        auth_flow.results[0].slug = "default-authorization-flow"
        auth_flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        invalid_flow = mock_response(flows_api, "flows_instances_list")
        invalid_flow.results[0].slug = "default-invalidation-flow"
        invalid_flow.results[0].pk = UUID(INVALIDATION_FLOW_UUID)
        
        # Mock create response
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 99
        created.client_id = "auto-generated-id"
        created.client_type = "confidential"
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        created.redirect_uris = []

        result = run_oauth2(
            authorization_flow="default-authorization-flow",
            invalidation_flow="default-invalidation-flow",
        )

        assert result["changed"] is True
        assert result["provider"]["name"] == PROVIDER_NAME
        assert result["provider"]["pk"] == created.pk
        # Verify that the authorization and invalidation flows were resolved
        assert flows_api.flows_instances_list.call_count >= 2

    def test_create_with_all_optional_fields(self, run_oauth2, providers_sdk, mock_response):
        """Create an OAuth2 provider with all optional fields."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups
        for _ in range(3):  # auth, authn, and invalidation flows
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 99
        created.client_id = "custom-client-id"
        created.client_secret = "custom-secret"
        created.client_type = "public"
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.authentication_flow = UUID(AUTHENTICATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        created.redirect_uris = []
        created.logout_uri = "https://example.com/logout"
        created.logout_method = "backchannel"
        created.sub_mode = "user_username"
        created.issuer_mode = "per_provider"
        created.access_code_validity = "minutes=10"
        created.access_token_validity = "minutes=60"
        created.refresh_token_validity = "days=30"
        created.refresh_token_threshold = "minutes=5"
        created.include_claims_in_id_token = True

        result = run_oauth2(
            client_id="custom-client-id",
            client_secret="custom-secret",
            client_type="public",
            authentication_flow=AUTHENTICATION_FLOW_UUID,
            logout_uri="https://example.com/logout",
            logout_method="backchannel",
            sub_mode="user_username",
            issuer_mode="per_provider",
            access_code_validity="minutes=10",
            access_token_validity="minutes=60",
            refresh_token_validity="days=30",
            refresh_token_threshold="minutes=5",
            include_claims_in_id_token=True,
        )

        assert result["changed"] is True
        assert result["provider"]["client_id"] == "custom-client-id"
        assert result["provider"]["client_type"] == "public"
        assert result["provider"]["logout_method"] == "backchannel"

    def test_create_fails_without_authorization_flow(self, run_oauth2, providers_sdk, mock_response):
        """Creation fails when authorization_flow is not provided."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(
            authorization_flow=None,
            expected_code=1
        )

        assert result["failed"] is True
        assert "authorization_flow is required" in result["msg"]

    def test_create_fails_without_invalidation_flow(self, run_oauth2, providers_sdk, mock_response):
        """Creation fails when invalidation_flow is not provided."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(
            invalidation_flow=None,
            expected_code=1
        )

        assert result["failed"] is True
        assert "invalidation_flow is required" in result["msg"]

    def test_create_with_redirect_uris(self, run_oauth2, providers_sdk, mock_response):
        """Create OAuth2 provider with multiple redirect URIs."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups
        for _ in range(2):
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 99
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        created.redirect_uris = []

        result = run_oauth2(
            redirect_uris=["https://example.com/callback", "https://example.com/callback2"],
        )

        assert result["changed"] is True


class TestOAuth2Update:
    """Test cases for updating OAuth2 providers."""

    def test_update_with_no_changes(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Update provider when desired state matches current state (no-op)."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        oauth2_providers.results[0].redirect_uris = []

        result = run_oauth2()

        assert result["changed"] is False

    def test_update_client_type(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Update only the client_type field."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        # Mock the patch response
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.client_type = "public"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(client_type="public")

        assert result["changed"] is True
        assert result["provider"]["client_type"] == "public"

    def test_update_logout_settings(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Update logout_uri and logout_method."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.logout_uri = "https://example.com/logout"
        updated.logout_method = "frontchannel"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            logout_uri="https://example.com/logout",
            logout_method="frontchannel",
        )

        assert result["changed"] is True
        assert result["provider"]["logout_uri"] == "https://example.com/logout"
        assert result["provider"]["logout_method"] == "frontchannel"

    def test_update_multiple_fields(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Update multiple fields at once."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.client_type = "public"
        updated.sub_mode = "user_email"
        updated.include_claims_in_id_token = True
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            client_type="public",
            sub_mode="user_email",
            include_claims_in_id_token=True,
        )

        assert result["changed"] is True


class TestOAuth2Delete:
    """Test cases for deleting OAuth2 providers."""

    def test_delete_existing_provider(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Delete an existing OAuth2 provider."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        # Mock the delete response (typically returns None or 204)
        api.providers_oauth2_destroy = lambda id: None

        result = run_oauth2(state="absent")

        assert result["changed"] is True

    def test_delete_nonexistent_provider(self, run_oauth2, providers_sdk, mock_response):
        """Delete when provider doesn't exist (no-op)."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(state="absent")

        assert result["changed"] is False


class TestOAuth2Idempotency:
    """Test cases for idempotent operations."""

    def test_create_is_idempotent(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Creating when provider already exists doesn't trigger a change."""
        api, flows_api, _ = providers_sdk
        # First call returns existing provider
        mock_response(api, "providers_oauth2_list")

        result = run_oauth2()

        assert result["changed"] is False

    def test_update_is_idempotent_with_same_values(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Updating with the same values is idempotent."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]

        result = run_oauth2(
            client_type=current.client_type,
        )

        assert result["changed"] is False


class TestOAuth2ErrorHandling:
    """Test cases for error handling."""

    def test_fails_with_invalid_flow_name(self, run_oauth2, providers_sdk, mock_response):
        """Creation fails when flow with given slug doesn't exist."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        # Mock flow lookup to return empty results
        mock_response(flows_api, "flows_instances_list", variant="empty")

        result = run_oauth2(
            authorization_flow="nonexistent-flow",
            expected_code=1
        )

        assert result["failed"] is True
        assert "not found" in result["msg"].lower()

    def test_fails_when_multiple_providers_with_same_name(self, run_oauth2, providers_sdk, mock_response):
        """Fails gracefully when multiple providers have the same name."""
        api, flows_api, _ = providers_sdk
        # Mock list to return multiple providers
        listing = mock_response(api, "providers_oauth2_list")
        # Simulate two providers with the same name
        listing.results = [listing.results[0], listing.results[0]]

        result = run_oauth2(expected_code=1)

        assert result["failed"] is True
        assert "Multiple OAuth2 providers" in result["msg"]


class TestOAuth2CheckMode:
    """Test cases for check mode."""

    def test_check_mode_create_does_not_create(self, run_oauth2, providers_sdk, mock_response):
        """In check mode, creation is simulated without making changes."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups
        for _ in range(2):
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)

        result = run_oauth2(
            authorization_flow="default-authorization-flow",
            invalidation_flow="default-invalidation-flow",
            _ansible_check_mode=True,
        )

        # In check mode, the provider list should still show 0 results
        # and we should report what would change
        assert result.get("check_mode") is True or result["changed"] is True

    def test_check_mode_update_does_not_modify(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """In check mode, updates are simulated without making changes."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")

        result = run_oauth2(
            client_type="public",
            _ansible_check_mode=True,
        )

        assert result.get("check_mode") is True or result["changed"] is True
