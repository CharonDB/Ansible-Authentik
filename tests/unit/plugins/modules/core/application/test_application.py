from typing import ClassVar
from unittest.mock import call

import pytest

from plugins.modules.core import application
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import (
    ModuleInitializationMixin,
    ResourceCheckModeMixin,
    ResourceCreateMixin,
    ResourceDeleteMixin,
    ResourceErrorMixin,
    ResourceUpdateMixin,
)


class ApplicationConfig(BaseModuleTests):
    MODULE = application
    RESOURCE_KEY = "application"

    LOOKUP_OPERATION = "core_applications_retrieve"
    CREATE_OPERATION = "core_applications_create"
    UPDATE_OPERATION = "core_applications_partial_update"
    DELETE_OPERATION = "core_applications_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"slug": "test-resource"}
    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "provider": 2,
        "backchannel_providers": [3, 4],
        "open_in_new_tab": True,
        "meta_launch_url": "https://portal.example.invalid",
        "meta_icon": "portal.svg",
        "meta_description": "Internal portal",
        "meta_publisher": "Engineering",
        "policy_engine_mode": "any",
        "group": "Tools",
    }
    UPDATE_PARAMETERS: ClassVar[dict] = {
        **OPTIONAL_PARAMETERS,
        "name": "Portal",
    }
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "name": "Test Resource",
        "provider": 1,
        "backchannel_providers": [1],
        "open_in_new_tab": False,
        "meta_launch_url": "https://example.com",
        "meta_icon": "test_meta_icon",
        "meta_description": "test_meta_description",
        "meta_publisher": "test_meta_publisher",
        "policy_engine_mode": "all",
        "group": "test_group",
    }
    INVALID_PARAMETERS: ClassVar[dict] = {
        "policy_engine_mode": ("invalid", ("policy_engine_mode", "any", "all")),
        "open_in_new_tab": ("invalid", ("open_in_new_tab", "bool")),
    }

    @pytest.fixture
    def create_parameters(self, required_parameters):
        return {**required_parameters, "name": "Portal"}


class TestApplicationInitialization(ApplicationConfig, ModuleInitializationMixin):
    pass


class TestApplicationCreate(ApplicationConfig, ResourceCreateMixin):
    def test_create_requires_name(self, run_module, missing_resource, lookup_call):
        result = run_module(expected_code=1)
        assert "name" in result["msg"]
        assert self.api.mock_calls == [lookup_call]


class TestApplicationUpdate(ApplicationConfig, ResourceUpdateMixin):
    pass


class TestApplicationDelete(ApplicationConfig, ResourceDeleteMixin):
    pass


class TestApplicationCheckMode(ApplicationConfig, ResourceCheckModeMixin):
    pass


class TestApplicationErrors(ApplicationConfig, ResourceErrorMixin):
    pass


class TestApplicationProviders(ApplicationConfig):
    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    @pytest.mark.parametrize("matches", [0, 2], ids=["missing", "ambiguous"])
    def test_unresolvable_provider(
        self, request, run_module, providers, mock_response, lookup_call, exists, matches
    ):
        request.getfixturevalue("existing_resource" if exists else "missing_resource")
        listing = mock_response(
            providers, "providers_oauth2_list", variant=None if matches else "empty"
        )
        if matches:
            listing.results[0].name = "portal"
            listing.results.append(listing.results[0].model_copy(update={"pk": 42}))

        result = run_module(expected_code=1, name="Portal", provider="portal")

        assert result["msg"] == (
            "Multiple OAuth2 providers found with name 'portal'"
            if matches
            else "OAuth2 provider with name 'portal' not found"
        )
        assert self.api.mock_calls == [lookup_call]
        providers.providers_oauth2_list.assert_called_once_with(name="portal")

    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    def test_resolve_named_providers(
        self, request, run_module, providers, mock_response, exists, create_method, update_method
    ):
        request.getfixturevalue("existing_resource" if exists else "missing_resource")
        listing = mock_response(providers, "providers_oauth2_list")
        listing.results[0].pk = 42
        listing.results[0].name = "portal"
        result = run_module(name="Portal", provider="portal", backchannel_providers=["portal", "3"])
        assert result["changed"] is True
        method = update_method if exists else create_method
        method.assert_called_once()
        key = "patched_application_request" if exists else "application_request"
        payload = method.call_args.kwargs[key]
        assert payload.provider == 42
        assert payload.backchannel_providers == [42, 3]
        assert providers.mock_calls == [call.providers_oauth2_list(name="portal")] * 2
