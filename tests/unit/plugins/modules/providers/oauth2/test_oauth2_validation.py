"""Tests for OAuth2 provider module error validation and edge cases."""
from uuid import UUID

import pytest

try:
    from authentik_client.models import RedirectURI, MatchingModeEnum
except ImportError:
    RedirectURI = None
    MatchingModeEnum = None


PROVIDER_NAME = "test-oauth2"
SERVER_URL = "https://authentik.example.invalid/api/v3"
AUTHORIZATION_FLOW_UUID = "00000000-0000-4000-8000-000000000001"
INVALIDATION_FLOW_UUID = "00000000-0000-4000-8000-000000000003"


class TestOAuth2Validation:
    """Test parameter validation."""

    def test_client_type_validation(self, run_oauth2, providers_sdk, mock_response):
        """Rejects invalid client_type values."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(
            client_type="invalid_type",
            expected_code=1
        )

        assert result["failed"] is True

    def test_logout_method_validation(self, run_oauth2, providers_sdk, mock_response):
        """Rejects invalid logout_method values."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(
            logout_method="invalid_method",
            expected_code=1
        )

        assert result["failed"] is True

    def test_sub_mode_validation(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Rejects invalid sub_mode values."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")

        result = run_oauth2(
            sub_mode="invalid_mode",
            expected_code=1
        )

        assert result["failed"] is True

    def test_issuer_mode_validation(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Rejects invalid issuer_mode values."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")

        result = run_oauth2(
            issuer_mode="invalid_mode",
            expected_code=1
        )

        assert result["failed"] is True

    def test_state_validation(self, run_oauth2, providers_sdk, mock_response):
        """Rejects invalid state values."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")

        result = run_oauth2(
            state="invalid_state",
            expected_code=1
        )

        assert result["failed"] is True


class TestOAuth2RedirectURIHandling:
    """Test redirect URI processing."""

    def test_empty_redirect_uris_list(self, run_oauth2, providers_sdk, mock_response):
        """Handle empty redirect URIs list."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups
        for _ in range(2):
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 100
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        created.redirect_uris = []

        result = run_oauth2(
            redirect_uris=[],
        )

        assert result["changed"] is True

    def test_redirect_uri_with_strict_matching_mode(self, run_oauth2, providers_sdk, mock_response):
        """Redirect URIs are created with STRICT matching mode by default."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups
        for _ in range(2):
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 100
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        redirect_uris = ["https://example.com/callback"]
        created.redirect_uris = [
            RedirectURI(url=uri, matching_mode=MatchingModeEnum.STRICT)
            for uri in redirect_uris
        ]

        result = run_oauth2(
            redirect_uris=redirect_uris,
        )

        assert result["changed"] is True


class TestOAuth2FlowResolution:
    """Test flow slug/UUID resolution."""

    def test_resolve_authorization_flow_by_slug(self, run_oauth2, providers_sdk, mock_response):
        """Resolve authorization flow by slug instead of UUID."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock flow lookups - first for authorization flow
        auth_flow = mock_response(flows_api, "flows_instances_list")
        auth_flow.results[0].slug = "default-authorization-flow"
        auth_flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        # Second for invalidation flow
        invalid_flow = mock_response(flows_api, "flows_instances_list")
        invalid_flow.results[0].slug = "default-invalidation-flow"
        invalid_flow.results[0].pk = UUID(INVALIDATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 100
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
        created.redirect_uris = []

        result = run_oauth2(
            authorization_flow="default-authorization-flow",
            invalidation_flow="default-invalidation-flow",
        )

        assert result["changed"] is True

    def test_resolve_all_three_flows(self, run_oauth2, providers_sdk, mock_response):
        """Resolve all three flows: authorization, authentication, and invalidation."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list", variant="empty")
        
        # Mock all three flow lookups
        for slug in ["default-authorization-flow", "default-authentication-flow", "default-invalidation-flow"]:
            flow = mock_response(flows_api, "flows_instances_list")
            flow.results[0].slug = slug
            flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
        
        created = mock_response(api, "providers_oauth2_create", status=201)
        created.name = PROVIDER_NAME
        created.pk = 100
        created.authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.authentication_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.invalidation_flow = UUID(AUTHORIZATION_FLOW_UUID)
        created.redirect_uris = []

        result = run_oauth2(
            authorization_flow="default-authorization-flow",
            authentication_flow="default-authentication-flow",
            invalidation_flow="default-invalidation-flow",
        )

        assert result["changed"] is True


class TestOAuth2TokenValidity:
    """Test token validity duration handling."""

    def test_set_access_code_validity(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set access code validity duration."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.access_code_validity = "minutes=5"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            access_code_validity="minutes=5",
        )

        assert result["changed"] is True

    def test_set_all_token_validity_durations(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set all token validity durations at once."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.access_code_validity = "minutes=10"
        updated.access_token_validity = "minutes=60"
        updated.refresh_token_validity = "days=30"
        updated.refresh_token_threshold = "minutes=5"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            access_code_validity="minutes=10",
            access_token_validity="minutes=60",
            refresh_token_validity="days=30",
            refresh_token_threshold="minutes=5",
        )

        assert result["changed"] is True


class TestOAuth2SubjectsAndIssuers:
    """Test subject identifier and issuer mode handling."""

    def test_set_subject_mode_hashed_user_id(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set subject mode to hashed_user_id."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.sub_mode = "hashed_user_id"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            sub_mode="hashed_user_id",
        )

        assert result["changed"] is True

    def test_set_subject_mode_user_email(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set subject mode to user_email."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.sub_mode = "user_email"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            sub_mode="user_email",
        )

        assert result["changed"] is True

    def test_set_issuer_mode_global(self, run_oauth2, providers_sdk, oauth2_providers, mock_response):
        """Set issuer mode to global."""
        api, flows_api, _ = providers_sdk
        mock_response(api, "providers_oauth2_list")
        current = oauth2_providers.results[0]
        
        updated = mock_response(api, "providers_oauth2_partial_update")
        updated.name = current.name
        updated.pk = current.pk
        updated.issuer_mode = "global"
        updated.authorization_flow = current.authorization_flow
        updated.invalidation_flow = current.invalidation_flow
        updated.redirect_uris = []

        result = run_oauth2(
            issuer_mode="global",
        )

        assert result["changed"] is True
