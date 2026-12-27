import json
from unittest.mock import Mock, call
from uuid import UUID

import pytest
from ansible.errors import AnsibleError
from authentik_client import ProvidersApi

from plugins.lookup.providers.oauth2 import LookupModule
from plugins.module_utils import authentik_lookup_module


@pytest.fixture
def lookup(monkeypatch, mock_api):
    client = Mock()
    client.providers = mock_api(ProvidersApi)
    monkeypatch.setattr(authentik_lookup_module, "AuthentikClient", Mock(return_value=client))
    plugin = LookupModule()
    options = {"server_url": "https://example.invalid", "api_token": "fixture-token"}
    monkeypatch.setattr(plugin, "set_options", Mock())
    monkeypatch.setattr(plugin, "get_option", options.get)
    return plugin, client, options


@pytest.mark.parametrize("by_id", [False, True])
def test_provider_metadata_excludes_secret(lookup, mock_response, by_id):
    plugin, client, options = lookup
    if by_id:
        options["id"] = 99
        provider = mock_response(client.providers, "providers_oauth2_retrieve")
        expected = call.providers_oauth2_retrieve(id=99)
    else:
        provider = mock_response(client.providers, "providers_oauth2_list").results[0]
        expected = call.providers_oauth2_list()

    result = plugin.run([])
    assert len(result) == len(result[0]) == 1
    item = result[0][0]
    assert item["pk"] == provider.pk
    assert item["name"] == provider.name
    assert item["authorization_flow"] == str(provider.authorization_flow)
    assert "client_secret" not in item
    assert provider.client_secret not in json.dumps(result)
    assert client.providers.mock_calls == [expected]
    client.close.assert_called_once_with()


@pytest.mark.parametrize("positional", [False, True])
def test_name_filter(lookup, mock_response, positional):
    plugin, client, options = lookup
    if not positional:
        options["name"] = "Portal"
    mock_response(client.providers, "providers_oauth2_list", variant="empty")
    assert plugin.run(["Portal"] if positional else []) == [[]]
    client.providers.providers_oauth2_list.assert_called_once_with(name="Portal")


def test_provider_filters(lookup, mock_response):
    plugin, client, options = lookup
    pk = UUID(int=1)
    filters = {
        "page": 2,
        "page_size": 10,
        "search": "portal",
        "include_claims_in_id_token": False,
        "client_type": "public",
        "ordering": "name",
    }
    options.update(filters, authorization_flow=str(pk), property_mappings=[str(pk)])
    mock_response(client.providers, "providers_oauth2_list")
    plugin.run([])
    client.providers.providers_oauth2_list.assert_called_once_with(
        **filters, authorization_flow=pk, property_mappings=[pk]
    )


@pytest.mark.parametrize(
    ("terms", "extra"),
    [
        ([""], {}),
        (["a", "b"], {}),
        (["a"], {"name": "b"}),
        (["a"], {"id": 1}),
        ([], {"id": 1, "page": 1}),
        ([], {"id": 0}),
        ([], {"signing_key": "bad"}),
        ([], {"property_mappings": ["bad"]}),
    ],
)
def test_invalid_filters_stop_before_request(lookup, terms, extra):
    plugin, client, options = lookup
    options.update(extra)
    with pytest.raises(AnsibleError):
        plugin.run(terms)
    assert client.providers.mock_calls == []
    client.close.assert_called_once_with()


def test_api_failure_omits_response_details(lookup, mock_error):
    plugin, client, _ = lookup
    mock_error(
        client.providers, "providers_oauth2_list", status=403, reason="synthetic-sensitive-detail"
    )
    with pytest.raises(AnsibleError) as error:
        plugin.run([])
    assert str(error.value) == "OAuth2 provider lookup failed (HTTP 403)"
    client.close.assert_called_once_with()
