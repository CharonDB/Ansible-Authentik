import json
from unittest.mock import Mock, call, create_autospec

import pytest
from ansible.module_utils import basic

from plugins.module_utils import authentik_base_module as base

SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def sdk(monkeypatch, mock_api, api_class):
    api = mock_api(api_class)
    monkeypatch.setattr("authentik_client.ApiClient", Mock())
    monkeypatch.setattr(f"authentik_client.{api_class.__name__}", Mock(return_value=api))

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


def _unimplemented_fixture(request):
    raise NotImplementedError(
        f"Fixture '{request.fixturename}' is not implemented for {request.node.name}. "
        "Define it with @pytest.fixture in the module's conftest.py or test class."
    )


def pytest_generate_tests(metafunc):
    if metafunc.cls is None:
        return

    for fixture in (
        "required_parameter",
        "optional_parameter",
        "update_parameter",
        "invalid_parameter",
    ):
        if fixture not in metafunc.fixturenames:
            continue
        parameters = getattr(metafunc.cls, fixture.upper() + "S", None)
        # Report missing definitions during fixture setup so other tests still run.
        if parameters is not None:
            metafunc.parametrize(fixture, list(parameters), indirect=True)


# Module-specific fixtures override these defaults through pytest's normal lookup.
required_parameter = pytest.fixture(name="required_parameter")(_unimplemented_fixture)
required_parameters = pytest.fixture(name="required_parameters")(_unimplemented_fixture)
optional_parameter = pytest.fixture(name="optional_parameter")(_unimplemented_fixture)
optional_parameters = pytest.fixture(name="optional_parameters")(_unimplemented_fixture)
matching_parameters = pytest.fixture(name="matching_parameters")(_unimplemented_fixture)
update_parameter = pytest.fixture(name="update_parameter")(_unimplemented_fixture)
update_parameters = pytest.fixture(name="update_parameters")(_unimplemented_fixture)
persist_update = pytest.fixture(name="persist_update")(_unimplemented_fixture)
invalid_parameter = pytest.fixture(name="invalid_parameter")(_unimplemented_fixture)
invalid_parameters = pytest.fixture(name="invalid_parameters")(_unimplemented_fixture)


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
