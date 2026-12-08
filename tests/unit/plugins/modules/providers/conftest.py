import json
from unittest.mock import create_autospec

import pytest
from authentik_client import ProvidersApi

from plugins.module_utils import authentik_base_module as base

SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def providers_sdk(monkeypatch, mock_api):
    api = mock_api(ProvidersApi)
    client_class = create_autospec(base.AuthentikClient, spec_set=True)
    client_class.return_value.providers = api
    # Also add FlowsApi for flow resolution
    flows_api = mock_api(type("FlowsApi", (), {}))
    client_class.return_value.flows = flows_api
    monkeypatch.setattr(base, "AuthentikClient", client_class)
    return api, client_class
