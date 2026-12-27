import json
from typing import ClassVar
from unittest.mock import call
from uuid import UUID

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

    def test_create_resolves_flow_slugs(
        self, run_module, missing_resource, create_method, flows, load_response
    ):
        flow_ids = {
            "authorize": AUTHORIZATION_FLOW,
            "authenticate": self.OPTIONAL_PARAMETERS["authentication_flow"],
            "invalidate": INVALIDATION_FLOW,
        }

        def find_flow(*, slug):
            listing = load_response("flows_instances_list")
            listing.results[0].slug = slug
            listing.results[0].pk = UUID(flow_ids[slug])
            return listing

        flows.flows_instances_list.side_effect = find_flow
        result = run_module(
            authorization_flow="authorize",
            authentication_flow="authenticate",
            invalidation_flow="invalidate",
        )

        assert result["changed"] is True
        create_method.assert_called_once()
        payload = create_method.call_args.kwargs["o_auth2_provider_request"]
        assert payload.authorization_flow == UUID(AUTHORIZATION_FLOW)
        assert payload.authentication_flow == UUID(flow_ids["authenticate"])
        assert payload.invalidation_flow == UUID(INVALIDATION_FLOW)
        assert flows.flows_instances_list.call_count == len(flow_ids)
        flows.flows_instances_list.assert_has_calls(
            [call(slug=slug) for slug in flow_ids], any_order=True
        )

    def test_matching_flow_slug_is_idempotent(
        self, run_module, existing_resource, flows, mock_response, lookup_call
    ):
        listing = mock_response(flows, "flows_instances_list")
        flow = listing.results[0]
        assert flow.pk == UUID(AUTHORIZATION_FLOW)
        result = run_module(authorization_flow=flow.slug)
        assert result["changed"] is False
        flows.flows_instances_list.assert_called_once_with(slug=flow.slug)
        assert self.api.mock_calls == [lookup_call]

    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    @pytest.mark.parametrize("failure", ["missing", "ambiguous", "unavailable"])
    def test_flow_lookup_failure_stops_writes(
        self,
        request,
        run_module,
        create_parameters,
        flows,
        mock_response,
        mock_error,
        lookup_call,
        exists,
        failure,
    ):
        request.getfixturevalue("existing_resource" if exists else "missing_resource")
        if failure == "unavailable":
            error = mock_error(flows, "flows_instances_list", status=503, reason="Unavailable")
            expected = f"Error looking up flow with slug 'authorize': {error}"
        elif failure == "missing":
            mock_response(flows, "flows_instances_list", variant="empty")
            expected = "Flow with slug 'authorize' not found"
        else:
            listing = mock_response(flows, "flows_instances_list")
            flow = listing.results[0]
            flow.slug = "authorize"
            listing.results.append(flow.model_copy(update={"pk": UUID(INVALIDATION_FLOW)}))
            expected = "Multiple flows found with slug 'authorize'"

        options = {**create_parameters, "authorization_flow": "authorize"}
        result = run_module(expected_code=1, **options)
        assert expected in result["msg"]
        flows.flows_instances_list.assert_called_once_with(slug="authorize")
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()

    def test_create_strict_redirect_uris(
        self, run_module, missing_resource, create_method, create_parameters
    ):
        urls = ["https://portal.example.invalid/callback", "https://app.example.invalid/callback"]
        result = run_module(**create_parameters, redirect_uris=urls)
        assert result["changed"] is True
        create_method.assert_called_once()
        payload = create_method.call_args.kwargs["o_auth2_provider_request"]
        assert payload.model_dump(mode="json")["redirect_uris"] == [
            {"url": url, "matching_mode": "strict"} for url in urls
        ]

    def test_redirect_uri_update_is_idempotent(
        self, run_module, existing_resource, persist_update, update_method, lookup_call
    ):
        url = "https://portal.example.invalid/callback"
        options = {"redirect_uris": [url]}
        preview = run_module(_ansible_check_mode=True, **options)
        assert preview["changed"] is True
        assert self.api.mock_calls == [lookup_call]
        self._assert_update(
            run_module,
            update_method,
            options,
            {"redirect_uris": [{"url": url, "matching_mode": "strict"}]},
        )
        assert run_module(**options)["changed"] is False
        update_method.assert_called_once()

    def test_supplied_secret_is_redacted(
        self, run_module, existing_resource, persist_update, update_method
    ):
        secret = "fixture-secret-for-redaction"
        result = run_module(client_secret=secret)
        assert result["changed"] is True
        assert (
            update_method.call_args.kwargs["patched_o_auth2_provider_request"].client_secret
            == secret
        )
        assert secret not in json.dumps(result)
        repeated = run_module(client_secret=secret)
        assert repeated["changed"] is False
        assert secret not in json.dumps(repeated)
        update_method.assert_called_once()
