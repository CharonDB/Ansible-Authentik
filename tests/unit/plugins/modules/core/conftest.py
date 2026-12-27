import json
from unittest.mock import call

import pytest
from ansible.module_utils import basic

SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def run_module(monkeypatch, capsys, sdk, module_main, required_parameters):
    monkeypatch.delenv("AUTHENTIK_SERVER_URL", raising=False)
    monkeypatch.delenv("AUTHENTIK_API_TOKEN", raising=False)

    def run(*, expected_code=0, **overrides):
        args = {
            "server_url": SERVER_URL,
            "api_token": "unit-test-token",
            **required_parameters,
            **overrides,
        }
        args = {key: value for key, value in args.items() if value is not None}
        monkeypatch.setattr(
            basic, "_ANSIBLE_ARGS", json.dumps({"ANSIBLE_MODULE_ARGS": args}).encode()
        )
        monkeypatch.setattr(basic, "_ANSIBLE_PROFILE", "legacy")
        with pytest.raises(SystemExit) as termination:
            module_main()
        assert termination.value.code == expected_code
        result = json.loads(capsys.readouterr().out)
        assert result.get("failed", False) is bool(expected_code)
        return result

    return run


@pytest.fixture
def resource_response(sdk, mock_response, lookup_operation):
    """Prepare the SDK lookup response before module-specific customization."""
    api, _ = sdk
    return mock_response(api, lookup_operation)


@pytest.fixture
def existing_resource(sdk, resource_response, mock_response, update_operation):
    """Use the module's populated lookup response and prepare an update response."""
    api, _ = sdk
    mock_response(api, update_operation)


@pytest.fixture
def missing_resource(sdk, mock_response, lookup_operation, create_operation):
    api, _ = sdk
    mock_response(api, lookup_operation, variant="empty")
    mock_response(api, create_operation, status=201)


@pytest.fixture
def create_method(sdk, create_operation):
    api, _ = sdk
    return getattr(api, create_operation)


@pytest.fixture
def update_method(sdk, update_operation):
    api, _ = sdk
    return getattr(api, update_operation)


@pytest.fixture
def delete_method(sdk, delete_operation):
    api, _ = sdk
    return getattr(api, delete_operation)


@pytest.fixture
def lookup_call(lookup_operation, required_parameters):
    return getattr(call, lookup_operation)(**required_parameters)


@pytest.fixture
def delete_call(delete_operation, delete_parameters):
    return getattr(call, delete_operation)(**delete_parameters)
