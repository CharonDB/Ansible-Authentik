import json
from typing import ClassVar
from unittest.mock import call
from uuid import UUID

import pytest
from ansible.errors import AnsibleError
from authentik_client import ProvidersApi

from plugins.lookup.providers import oauth2
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
)


class OAuth2LookupConfig(BaseLookupTests):
    MODULE = oauth2
    DOMAIN = "providers"
    API_CLASS = ProvidersApi
    LIST_OPERATION = "providers_oauth2_list"
    RETRIEVE_OPERATION = "providers_oauth2_retrieve"
    ERROR_OPERATION = RETRIEVE_OPERATION
    ERROR_OPTIONS: ClassVar = {"id": 1}

    def check_page_results(self, results, first):
        assert all("client_secret" not in item for item in results)

    @pytest.fixture(
        params=[
            ([""], {}),
            (["a", "b"], {}),
            (["a"], {"name": "b"}),
            (["a"], {"id": 1}),
            ([], {"id": 1, "page": 1}),
            ([], {"id": 0}),
            ([], {"signing_key": "bad"}),
            ([], {"property_mappings": ["bad"]}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture(params=[True, False], ids=["term", "keyword"])
    def lookup_filters(self, request):
        if request.param:
            return ["Portal"], {}, {"name": "Portal"}
        return [], {"name": "Portal"}, {"name": "Portal"}


class TestOAuth2LookupPagination(OAuth2LookupConfig, LookupPaginationMixin):
    pass


class TestOAuth2LookupValidation(OAuth2LookupConfig, LookupValidationMixin):
    pass


class TestOAuth2LookupResult(OAuth2LookupConfig):
    @pytest.mark.parametrize("by_id", [False, True])
    def test_provider_metadata_excludes_secret(self, mock_response, by_id):
        if by_id:
            provider = mock_response(self.api, self.RETRIEVE_OPERATION)
            expected = call.providers_oauth2_retrieve(id=99)
        else:
            provider = mock_response(self.api, self.LIST_OPERATION).results[0]
            expected = call.providers_oauth2_list()

        result = self.run_lookup(**({"id": 99} if by_id else {}))
        assert len(result) == len(result[0]) == 1
        item = result[0][0]
        assert item["pk"] == provider.pk
        assert item["name"] == provider.name
        assert item["authorization_flow"] == str(provider.authorization_flow)
        assert "client_secret" not in item
        assert provider.client_secret not in json.dumps(result)
        assert self.api.mock_calls == [expected]
        self.client.close.assert_called_once_with()


class TestOAuth2LookupFilters(OAuth2LookupConfig, LookupFilterMixin):
    def test_provider_filters(self, mock_response):
        pk = UUID(int=1)
        filters = {
            "page": 2,
            "page_size": 10,
            "search": "portal",
            "include_claims_in_id_token": False,
            "client_type": "public",
            "ordering": "name",
        }
        mock_response(self.api, self.LIST_OPERATION)
        self.run_lookup(**filters, authorization_flow=str(pk), property_mappings=[str(pk)])
        self.api.providers_oauth2_list.assert_called_once_with(
            **filters, authorization_flow=pk, property_mappings=[pk]
        )


class TestOAuth2LookupErrors(OAuth2LookupConfig, LookupErrorMixin):
    def test_api_failure_omits_response_details(self, mock_error):
        mock_error(self.api, self.LIST_OPERATION, status=403, reason="synthetic-sensitive-detail")
        with pytest.raises(AnsibleError) as error:
            self.run_lookup([])
        assert str(error.value) == "OAuth2 provider lookup failed (HTTP 403)"
        self.client.close.assert_called_once_with()
