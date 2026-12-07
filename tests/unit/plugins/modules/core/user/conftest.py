import json
from unittest.mock import create_autospec

import pytest
from ansible.module_utils import basic
from authentik_client import CoreApi

from plugins.module_utils import authentik_base_module as base
from plugins.modules.core import user

USERNAME = "alice"
SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def sdk(monkeypatch, mock_api):
    api = mock_api(CoreApi)
    client_class = create_autospec(base.AuthentikClient, spec_set=True)
    client_class.return_value.core = api
    monkeypatch.setattr(base, "AuthentikClient", client_class)
    return api, client_class


@pytest.fixture
def run_user(monkeypatch, capsys, sdk):
    # sdk replaces the Authentik client; isolate arguments from the environment.
    monkeypatch.delenv("AUTHENTIK_SERVER_URL", raising=False)
    monkeypatch.delenv("AUTHENTIK_API_TOKEN", raising=False)

    def run(*, expected_code=0, **overrides):
        # Overrides replace defaults; None omits an argument for validation tests.
        args = {
            "server_url": SERVER_URL,
            "api_token": "unit-test-token",
            "username": USERNAME,
            **overrides,
        }
        args = {key: value for key, value in args.items() if value is not None}
        # Let Ansible validate arguments, redact secrets, and terminate normally.
        monkeypatch.setattr(
            basic, "_ANSIBLE_ARGS", json.dumps({"ANSIBLE_MODULE_ARGS": args}).encode()
        )
        monkeypatch.setattr(basic, "_ANSIBLE_PROFILE", "legacy")
        # Ansible exits after writing JSON; check the exit code and parse its result.
        with pytest.raises(SystemExit) as termination:
            user.main()
        assert termination.value.code == expected_code
        result = json.loads(capsys.readouterr().out)
        assert result.get("failed", False) is bool(expected_code)
        return result

    return run


@pytest.fixture
def users(sdk, mock_response):
    api, _ = sdk
    listing = mock_response(api, "core_users_list")
    listing.results[0].username = USERNAME
    listing.results[0].pk = 42
    return listing
