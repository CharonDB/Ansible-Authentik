import json
from unittest.mock import create_autospec

import pytest
from authentik_client import CoreApi

from plugins.module_utils import authentik_base_module as base

USERNAME = "alice"
SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def sdk(monkeypatch, mock_api):
    api = mock_api(CoreApi)
    client_class = create_autospec(base.AuthentikClient, spec_set=True)
    client_class.return_value.core = api
    monkeypatch.setattr(base, "AuthentikClient", client_class)
    return api, client_class
