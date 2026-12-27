from typing import ClassVar

import pytest

from plugins.modules.providers import oauth2
from tests.unit.base import BaseModuleTests
from tests.unit.mixin import (
    ModuleInitializationMixin,
    ResourceCheckModeMixin,
    ResourceCreateMixin,
    ResourceDeleteMixin,
    ResourceErrorMixin,
    ResourceListLookupMixin,
    ResourceUpdateMixin,
)

AUTHORIZATION_FLOW = "00000000-0000-4000-8000-000000000001"
INVALIDATION_FLOW = "00000000-0000-4000-8000-000000000003"


class TestOAuth2Provider(
    BaseModuleTests,
    ModuleInitializationMixin,
    ResourceCreateMixin,
    ResourceUpdateMixin,
    ResourceDeleteMixin,
    ResourceCheckModeMixin,
    ResourceErrorMixin,
    ResourceListLookupMixin,
):
    MODULE = oauth2
    RESOURCE_KEY = "provider"

    LOOKUP_OPERATION = "providers_oauth2_list"
    CREATE_OPERATION = "providers_oauth2_create"
    UPDATE_OPERATION = "providers_oauth2_partial_update"
    DELETE_OPERATION = "providers_oauth2_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"name": "test-oauth2"}
    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "client_id": "portal-client",
        "client_secret": "fixture-only-secret",
        "client_type": "public",
        "authentication_flow": "00000000-0000-4000-8000-000000000002",
        "logout_uri": "https://portal.example.invalid/logout",
        "logout_method": "frontchannel",
        "sub_mode": "user_email",
        "issuer_mode": "global",
        "access_code_validity": "minutes=2",
        "access_token_validity": "minutes=30",
        "refresh_token_validity": "days=7",
        "refresh_token_threshold": "minutes=15",
        "include_claims_in_id_token": True,
        "signing_key": "00000000-0000-4000-8000-000000000004",
        "encryption_key": "00000000-0000-4000-8000-000000000005",
        "property_mappings": ["00000000-0000-4000-8000-000000000006"],
        "jwt_federation_sources": ["00000000-0000-4000-8000-000000000007"],
        "jwt_federation_providers": [7, 8],
    }
    UPDATE_PARAMETERS: ClassVar[dict] = {
        **OPTIONAL_PARAMETERS,
        "authorization_flow": "00000000-0000-4000-8000-000000000008",
        "invalidation_flow": "00000000-0000-4000-8000-000000000009",
    }
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "client_id": "test-client-id",
        "client_type": "confidential",
        "authorization_flow": AUTHORIZATION_FLOW,
        "invalidation_flow": INVALIDATION_FLOW,
        "access_code_validity": "minutes=10",
        "access_token_validity": "hours=1",
        "refresh_token_validity": "days=1",
        "refresh_token_threshold": "minutes=5",
        "sub_mode": "user_username",
        "issuer_mode": "per_provider",
        "logout_method": "backchannel",
        "include_claims_in_id_token": False,
    }
    INVALID_PARAMETERS: ClassVar[dict] = {
        "client_type": ("invalid", ("client_type", "confidential", "public")),
        "logout_method": ("invalid", ("logout_method", "frontchannel", "backchannel")),
        "sub_mode": ("invalid", ("sub_mode", "user_email")),
        "issuer_mode": ("invalid", ("issuer_mode", "per_provider", "global")),
        "jwt_federation_providers": (["invalid"], ("jwt_federation_providers", "int")),
    }

    @pytest.fixture
    def create_parameters(self, required_parameters):
        return {
            **required_parameters,
            "authorization_flow": AUTHORIZATION_FLOW,
            "invalidation_flow": INVALIDATION_FLOW,
        }

    @pytest.mark.parametrize("field", ["authorization_flow", "invalidation_flow"])
    def test_missing_creation_flow(
        self, run_module, missing_resource, create_parameters, lookup_call, field
    ):
        options = {**create_parameters, field: None}
        result = run_module(expected_code=1, **options)
        assert result["msg"] == f"{field} is required when creating an OAuth2 provider"
        assert self.api.mock_calls == [lookup_call]
