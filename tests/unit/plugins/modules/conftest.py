from unittest.mock import Mock, create_autospec

import pytest
from authentik_client import CoreApi

from plugins.module_utils import authentik_base_module as base

USERNAME = "alice"
SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def sdk(monkeypatch, mock_api):
    api = mock_api(CoreApi)
    monkeypatch.setattr("authentik_client.ApiClient", Mock())
    monkeypatch.setattr("authentik_client.CoreApi", Mock(return_value=api))

    # Run real configuration validation while recording construction and cleanup.
    real_client = base.AuthentikClient
    client_class = create_autospec(real_client, spec_set=True)

    def build_client(*args, **kwargs):
        client = real_client(*args, **kwargs)
        client.close = Mock(wraps=client.close)
        client_class.return_value = client
        return client

    client_class.side_effect = build_client
    monkeypatch.setattr(base, "AuthentikClient", client_class)
    return api, client_class
