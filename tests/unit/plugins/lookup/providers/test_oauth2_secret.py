from unittest.mock import Mock, call

import pytest
from ansible.errors import AnsibleError
from authentik_client import ProvidersApi

from plugins.lookup.providers.oauth2_secret import LookupModule
from plugins.module_utils import authentik_lookup_module


@pytest.fixture
def lookup(monkeypatch, mock_api):
    client = Mock()
    client.providers = mock_api(ProvidersApi)
    monkeypatch.setattr(authentik_lookup_module, "AuthentikClient", Mock(return_value=client))
    plugin = LookupModule()
    options = {
        "server_url": "https://example.invalid",
        "api_token": "fixture-token",
        "verify_ssl": True,
    }
    monkeypatch.setattr(plugin, "set_options", Mock())
    monkeypatch.setattr(plugin, "get_option", options.get)
    return plugin, client


def test_exact_name_returns_only_secret(lookup, mock_response):
    plugin, client = lookup
    provider = mock_response(client.providers, "providers_oauth2_list").results[0]
    assert plugin.run([provider.name]) == [provider.client_secret]
    client.providers.providers_oauth2_list.assert_called_once_with(name=provider.name)
    client.close.assert_called_once_with()


@pytest.mark.parametrize("terms", [[], [" "], ["a", "b"], [42]])
def test_require_single_name(lookup, terms):
    plugin, client = lookup
    with pytest.raises(AnsibleError, match="exactly one"):
        plugin.run(terms)
    assert client.providers.mock_calls == []
    client.close.assert_called_once_with()


@pytest.mark.parametrize(
    "case", ["missing", "different", "ambiguous", "paginated", "unavailable", "error"]
)
def test_fail_closed(lookup, mock_response, case):
    plugin, client = lookup
    listing = mock_response(client.providers, "providers_oauth2_list")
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
        client.providers.providers_oauth2_list.side_effect = ValueError(secret)
    with pytest.raises(AnsibleError) as error:
        plugin.run([name])
    assert secret not in str(error.value)
    assert client.providers.mock_calls == [call.providers_oauth2_list(name=name)]
    client.close.assert_called_once_with()
