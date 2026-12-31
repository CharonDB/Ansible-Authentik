from unittest.mock import call

import pytest
from ansible.errors import AnsibleError
from authentik_client import ProvidersApi

from plugins.lookup.providers import oauth2_secret
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import LookupErrorMixin, LookupValidationMixin


class OAuth2SecretLookupConfig(BaseLookupTests):
    MODULE = oauth2_secret
    DOMAIN = "providers"
    API_CLASS = ProvidersApi
    LIST_OPERATION = "providers_oauth2_list"
    ERROR_TERMS = ("portal",)
    VALIDATION_MESSAGE = "exactly one"

    @pytest.fixture(params=[[], [" "], ["a", "b"], [42]])
    def invalid_lookup(self, request):
        return request.param, {}


class TestOAuth2SecretLookupErrors(OAuth2SecretLookupConfig, LookupErrorMixin):
    pass


class TestOAuth2SecretLookupValidation(OAuth2SecretLookupConfig, LookupValidationMixin):
    pass


class TestOAuth2SecretLookupResult(OAuth2SecretLookupConfig):
    def test_exact_name_returns_only_secret(self, mock_response):
        provider = mock_response(self.api, self.LIST_OPERATION).results[0]
        assert self.run_lookup([provider.name]) == [provider.client_secret]
        self.api.providers_oauth2_list.assert_called_once_with(name=provider.name)
        self.client.close.assert_called_once_with()

    @pytest.mark.parametrize(
        "case", ["missing", "different", "ambiguous", "paginated", "unavailable", "error"]
    )
    def test_fail_closed(self, mock_response, case):
        listing = mock_response(self.api, self.LIST_OPERATION)
        provider = listing.results[0]
        secret = provider.client_secret
        name = provider.name
        if case == "missing":
            listing.results.clear()
        elif case == "different":
            provider.name = name.upper()
        elif case == "ambiguous":
            listing.results.append(provider.model_copy(update={"pk": 100}))
        elif case == "paginated":
            listing.pagination.count = 2
        elif case == "unavailable":
            provider.client_secret = ""
        else:
            self.api.providers_oauth2_list.side_effect = ValueError(secret)
        with pytest.raises(AnsibleError) as error:
            self.run_lookup([name])
        assert secret not in str(error.value)
        assert self.api.mock_calls == [call.providers_oauth2_list(name=name)]
        self.client.close.assert_called_once_with()
