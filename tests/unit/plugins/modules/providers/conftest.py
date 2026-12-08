import json
from unittest.mock import create_autospec

import pytest
from authentik_client import ProvidersApi, FlowsApi

from plugins.module_utils import authentik_base_module as base

SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def providers_sdk(monkeypatch, mock_api):
    api = mock_api(ProvidersApi)
    flows_api = mock_api(FlowsApi)
    client_class = create_autospec(base.AuthentikClient, spec_set=True)
    client_class.return_value.providers = api
    client_class.return_value.flows = flows_api
    monkeypatch.setattr(base, "AuthentikClient", client_class)
    return api, flows_api, client_class
