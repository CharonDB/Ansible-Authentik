from typing import ClassVar
from unittest.mock import call
from uuid import UUID

import pytest

from plugins.modules.providers import oauth2
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import (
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


class OAuth2ProviderConfig(BaseModuleTests):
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

    @staticmethod
    def expected_request_error(error):
        status = getattr(error, "status", None)
        if status is not None:
            return f"OAuth2 provider request failed (HTTP {status})"
        return f"OAuth2 provider request failed ({type(error).__name__})"

    @pytest.fixture
    def create_parameters(self, required_parameters):
        return {
            **required_parameters,
            "authorization_flow": AUTHORIZATION_FLOW,
            "invalidation_flow": INVALIDATION_FLOW,
        }


class TestOAuth2Initialization(OAuth2ProviderConfig, ModuleInitializationMixin):
    pass


class TestOAuth2Create(OAuth2ProviderConfig, ResourceCreateMixin):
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

    def test_create_strict_redirect_uris(
        self, run_module, missing_resource, create_method, create_parameters
    ):
        urls = ["https://portal.example.invalid/callback", "https://app.example.invalid/callback"]
        result = run_module(**create_parameters, redirect_uris=urls)
        assert result["changed"] is True
        create_method.assert_called_once()
        payload = create_method.call_args.kwargs["o_auth2_provider_request"]
        assert payload.to_dict()["redirect_uris"] == [
            {"url": url, "matching_mode": "strict"} for url in urls
        ]


class TestOAuth2Flows(OAuth2ProviderConfig):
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
            mock_error(flows, "flows_instances_list", status=503, reason="Unavailable")
            expected = "OAuth2 flow lookup failed (HTTP 503)"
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


class TestOAuth2Update(OAuth2ProviderConfig, ResourceUpdateMixin):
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


class TestOAuth2Delete(OAuth2ProviderConfig, ResourceDeleteMixin):
    pass


class TestOAuth2CheckMode(OAuth2ProviderConfig, ResourceCheckModeMixin):
    pass


class TestOAuth2Errors(OAuth2ProviderConfig, ResourceErrorMixin):
    pass


class TestOAuth2Lookup(OAuth2ProviderConfig, ResourceListLookupMixin):
    pass


class TestOAuth2Secrets(OAuth2ProviderConfig):
    @pytest.mark.parametrize("supply_secret", [False, True], ids=["generated", "supplied"])
    def test_create_and_repeat_keep_secret_private(
        self,
        run_module,
        create_parameters,
        create_method,
        lookup_call,
        assert_private,
        resource_response,
        load_response,
        supply_secret,
    ):
        created = load_response(self.CREATE_OPERATION, status=201)
        secret = "synthetic-creation-value" if supply_secret else created.client_secret
        created.client_secret = secret
        create_method.return_value = created
        resource_response.results = [created]
        self.api.providers_oauth2_list.side_effect = [
            load_response(self.LOOKUP_OPERATION, variant="empty"),
            resource_response,
        ]
        options = dict(create_parameters)
        if supply_secret:
            options["client_secret"] = secret

        result = run_module(**options)
        assert_private(result, secret)
        assert result["changed"] is True
        assert result["provider"]["client_id"] == created.client_id
        assert create_method.call_args.kwargs["o_auth2_provider_request"].client_secret == (
            secret if supply_secret else None
        )
        repeated = run_module(**options)
        assert_private(repeated, secret)
        assert repeated["changed"] is False
        create_method.assert_called_once()
        assert self.api.mock_calls[-1] == lookup_call

    @pytest.mark.parametrize("check_mode", [False, True], ids=["apply", "check"])
    @pytest.mark.parametrize("rotate", [False, True], ids=["keep", "rotate"])
    def test_existing_secret_stays_private(
        self,
        run_module,
        existing_resource,
        resource_response,
        persist_update,
        update_method,
        lookup_call,
        assert_private,
        check_mode,
        rotate,
    ):
        current = resource_response.results[0]
        original = current.client_secret
        replacement = "synthetic-rotation-value"
        options = {"client_secret": replacement} if rotate else {}
        result = run_module(_ansible_check_mode=check_mode, **options)
        assert_private(result, original, replacement)
        assert result["changed"] is rotate
        assert result["provider"]["pk"] == current.pk
        if check_mode or not rotate:
            assert self.api.mock_calls == [lookup_call]
            return

        assert (
            update_method.call_args.kwargs["patched_o_auth2_provider_request"].client_secret
            == replacement
        )
        repeated = run_module(**options)
        assert_private(repeated, original, replacement)
        assert repeated["changed"] is False
        update_method.assert_called_once()

    def test_unrelated_update_keeps_existing_secret_private(
        self,
        run_module,
        existing_resource,
        resource_response,
        persist_update,
        update_method,
        assert_private,
    ):
        secret = resource_response.results[0].client_secret
        result = run_module(client_id="new-client-id")
        assert_private(result, secret)
        assert result["changed"] is True
        patch = update_method.call_args.kwargs["patched_o_auth2_provider_request"]
        assert "client_secret" not in patch.model_fields_set

    @pytest.mark.parametrize("operation", ["lookup", "create", "update", "delete", "flow"])
    def test_api_errors_keep_secrets_private(
        self,
        request,
        run_module,
        flows,
        mock_error,
        resource_response,
        create_parameters,
        assert_private,
        operation,
    ):
        existing = resource_response.results[0].client_secret
        supplied = "synthetic-input-value"
        generated = "synthetic-response-value"
        options = {"client_secret": supplied}
        api = self.api
        if operation == "flow":
            api = flows
            method = "flows_instances_list"
            options["authorization_flow"] = "authorize"
        else:
            method = request.getfixturevalue(f"{operation}_operation")
        if operation == "create":
            request.getfixturevalue("missing_resource")
            options.update(create_parameters)
        elif operation == "delete":
            options = {"state": "absent"}
        error = mock_error(api, method, status=403, reason="Forbidden")
        error.body = f'{{"client_secret":"{generated}","detail":"{supplied}"}}'
        error.headers = {"X-Test": existing}
        error.data = {"client_secret": existing}

        result = run_module(expected_code=1, **options)
        assert_private(result, supplied, generated, existing)
        assert "403" in result["msg"]
        assert "provider" not in result
        self.client_class.return_value.close.assert_called_once_with()

    def test_invalid_response_keeps_secret_private(
        self, run_module, existing_resource, update_method, assert_private
    ):
        secret = "synthetic-response-value"
        update_method.side_effect = ValueError(f"Invalid response with client_secret={secret}")
        result = run_module(client_id="new-client", include_client_secret=True, expected_code=1)
        assert_private(result, secret)
        assert "ValueError" in result["msg"]

    def test_check_mode_create_keeps_secret_private(
        self, run_module, missing_resource, create_parameters, lookup_call, assert_private
    ):
        supplied = "synthetic-input-value"
        result = run_module(**create_parameters, client_secret=supplied, _ansible_check_mode=True)
        assert_private(result, supplied)
        assert result["changed"] is True
        assert self.api.mock_calls == [lookup_call]

    def test_opt_in_returns_generated_secret_without_extra_lookup(
        self,
        run_module,
        missing_resource,
        create_parameters,
        create_method,
        lookup_call,
        create_call,
    ):
        result = run_module(**create_parameters, include_client_secret=True, _ansible_no_log=True)
        assert result["changed"] is True
        assert result["provider"]["client_secret"] == create_method.return_value.client_secret
        assert self.api.mock_calls == [lookup_call, create_call]

    @pytest.mark.parametrize("include,check", [(True, False), (False, False), (True, True)])
    def test_secret_visibility_does_not_change_provider(
        self, run_module, existing_resource, resource_response, lookup_call, include, check
    ):
        original = resource_response.results[0].client_secret
        result = run_module(
            include_client_secret=include, _ansible_check_mode=check, _ansible_no_log=True
        )
        expected = original if include and not check else "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"
        assert result["provider"]["client_secret"] == expected
        assert result["changed"] is False
        assert self.api.mock_calls == [lookup_call]

    def test_opt_in_preserves_ansible_input_redaction(
        self, run_module, existing_resource, resource_response, assert_private
    ):
        secret = resource_response.results[0].client_secret
        result = run_module(client_secret=secret, include_client_secret=True)
        assert_private(result, secret)
        assert result["changed"] is False
