from unittest.mock import MagicMock

import pytest

from plugins.module_utils import authentik_client as authentik_client_module
from plugins.module_utils.authentik_client import (
    AuthentikClient,
    AuthentikClientConfigurationError,
)


@pytest.fixture(autouse=True)
def fake_authentik_client_sdk(monkeypatch):
    """Stand in for the real `authentik_client` PyPI package, which isn't
    required to be installed just to run these unit tests."""
    fake_sdk = MagicMock()
    fake_sdk.Configuration.return_value = MagicMock()
    fake_sdk.ApiClient.return_value = MagicMock()

    monkeypatch.setattr(authentik_client_module, "authentik_client", fake_sdk)
    monkeypatch.setattr(authentik_client_module, "HAS_AUTHENTIK_CLIENT", True)
    return fake_sdk


def test_requires_the_sdk_package(monkeypatch):
    """Reject client construction when the Authentik SDK is unavailable."""
    monkeypatch.setattr(authentik_client_module, "HAS_AUTHENTIK_CLIENT", False)

    with pytest.raises(AuthentikClientConfigurationError):
        AuthentikClient(host="https://authentik.example.com", token="secret")


def test_requires_host():
    """Reject client construction without a host."""
    with pytest.raises(AuthentikClientConfigurationError, match="host"):
        AuthentikClient(host=None, token="secret")


def test_requires_token():
    """Reject client construction without a token."""
    with pytest.raises(AuthentikClientConfigurationError, match="token"):
        AuthentikClient(host="https://authentik.example.com", token=None)


def test_builds_configuration_from_host_and_token(fake_authentik_client_sdk):
    """Configure the SDK with the host, token, and SSL verification setting."""
    client = AuthentikClient(
        host="https://authentik.example.com",
        token="secret",
        verify_ssl=False,
    )

    fake_authentik_client_sdk.Configuration.assert_called_once_with(
        host="https://authentik.example.com/api/v3",
        access_token="secret",
    )
    configuration = fake_authentik_client_sdk.Configuration.return_value
    assert configuration.verify_ssl is False
    fake_authentik_client_sdk.ApiClient.assert_called_once_with(configuration)
    assert client.host == "https://authentik.example.com/api/v3"


def test_core_api_is_a_cached_property(fake_authentik_client_sdk):
    """Create the core API once and reuse it for subsequent accesses."""
    client = AuthentikClient(host="https://authentik.example.com", token="secret")

    first = client.core
    second = client.core

    fake_authentik_client_sdk.CoreApi.assert_called_once_with(client.api_client)
    assert first is second


def test_close_closes_the_api_client(fake_authentik_client_sdk):
    """Close the underlying SDK API client."""
    client = AuthentikClient(host="https://authentik.example.com", token="secret")

    client.close()

    client.api_client.close.assert_called_once()


def test_context_manager_closes_on_exit(fake_authentik_client_sdk):
    """Close the SDK API client when leaving the context manager."""
    with AuthentikClient(host="https://authentik.example.com", token="secret") as client:
        pass

    client.api_client.close.assert_called_once()
