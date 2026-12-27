import traceback
import types
import uuid
from unittest.mock import MagicMock

import pytest
from ansible.errors import AnsibleError

from plugins.module_utils import authentik_lookup_module as lookup_base_module
from plugins.module_utils.authentik_lookup_module import AuthentikLookupModule


class DummyLookup(AuthentikLookupModule):
    def __init__(self, options, response=None):
        self._options = options
        self.response = response

    def set_options(self, var_options=None, direct=None):
        return None

    def get_option(self, name):
        return self._options.get(name)

    def exec_lookup(self, terms):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


@pytest.mark.parametrize(
    ("options", "missing"),
    [
        ({"api_token": "secret"}, "server_url"),
        ({"server_url": "https://authentik.example.com/api/v3"}, "api_token"),
    ],
)
def test_missing_connection_options_are_rejected(monkeypatch, options, missing):
    """Reject missing connection options before constructing a client."""
    client_factory = MagicMock()
    monkeypatch.setattr(lookup_base_module, "AuthentikClient", client_factory)

    with pytest.raises(AnsibleError, match=missing):
        DummyLookup(options).run([])

    client_factory.assert_not_called()


@pytest.mark.parametrize("verify_ssl", [None, False])
def test_client_receives_connection_options(monkeypatch, verify_ssl):
    """Pass connection options to the client and close it after the lookup."""
    client_factory = MagicMock()
    monkeypatch.setattr(lookup_base_module, "AuthentikClient", client_factory)
    options = {
        "server_url": "https://authentik.example.com/api/v3",
        "api_token": "secret",
        "verify_ssl": verify_ssl,
    }

    DummyLookup(options).run([])

    expected = {"host": options["server_url"], "token": options["api_token"]}
    if verify_ssl is not None:
        expected["verify_ssl"] = verify_ssl
    client_factory.assert_called_once_with(**expected)
    client_factory.return_value.close.assert_called_once_with()


def test_extract_results_supports_paginated_and_empty_responses():
    """Extract results from paginated objects, dictionaries, and empty responses."""
    lookup = DummyLookup({})
    assert lookup.extract_results(types.SimpleNamespace(results=["one"])) == ["one"]
    assert lookup.extract_results(types.SimpleNamespace(results=None)) == []
    assert lookup.extract_results({"results": ["one"]}) == ["one"]
    assert lookup.extract_results(None) == []


def test_run_serializes_sdk_results_and_closes_client(monkeypatch):
    """Serialize SDK lookup results and close the client."""
    client_factory = MagicMock()
    monkeypatch.setattr(lookup_base_module, "AuthentikClient", client_factory)
    identifier = uuid.UUID("12345678-1234-5678-1234-567812345678")
    response = types.SimpleNamespace(
        results=[types.SimpleNamespace(to_dict=lambda: {"pk": identifier})]
    )
    lookup = DummyLookup({"server_url": "http://localhost", "api_token": "secret"}, response)

    assert lookup.run([]) == [[{"pk": str(identifier)}]]
    client_factory.return_value.close.assert_called_once_with()


def test_run_closes_client_and_sanitizes_error_traceback(monkeypatch):
    """Close the client and exclude the API token from lookup error tracebacks."""
    client_factory = MagicMock()
    monkeypatch.setattr(lookup_base_module, "AuthentikClient", client_factory)
    lookup = DummyLookup(
        {"server_url": "http://localhost", "api_token": "super-secret-token"},
        RuntimeError("request failed for super-secret-token"),
    )

    with pytest.raises(AnsibleError) as exc:
        lookup.run([])

    assert "super-secret-token" not in "".join(traceback.format_exception(exc.value))
    client_factory.return_value.close.assert_called_once_with()


def test_client_construction_error_traceback_does_not_include_token(monkeypatch):
    """Exclude the API token from client construction error tracebacks."""

    def failing_client(**kwargs):
        raise RuntimeError(f"cannot connect with {kwargs['token']}")

    monkeypatch.setattr(lookup_base_module, "AuthentikClient", failing_client)
    lookup = DummyLookup({"server_url": "http://localhost", "api_token": "secret"})

    with pytest.raises(AnsibleError) as exc:
        lookup.run([])

    assert "secret" not in "".join(traceback.format_exception(exc.value))


def test_query_params_materialize_lazy_list_entries():
    class LazyNames(list):
        def __iter__(self):
            return (resolve() for resolve in super().__iter__())

    names = LazyNames([lambda: "Engineering", lambda: "Support"])
    lookup = DummyLookup({"groups_by_name": names, "is_active": False})

    assert lookup.get_query_params(["groups_by_name", "is_active", "email"]) == {
        "groups_by_name": ["Engineering", "Support"],
        "is_active": False,
    }
