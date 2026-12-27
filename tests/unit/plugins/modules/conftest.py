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


def _unimplemented_fixture(request):
    raise NotImplementedError(
        f"Fixture '{request.fixturename}' is not implemented for {request.node.name}. "
        "Define it with @pytest.fixture in the module's conftest.py or test class."
    )


def pytest_generate_tests(metafunc):
    if metafunc.cls is None:
        return

    for fixture in ("required_parameter", "optional_parameter", "update_parameter", "invalid_parameter"):
        if fixture not in metafunc.fixturenames:
            continue
        parameters = getattr(metafunc.cls, fixture.upper() + "S", None)
        # Report missing definitions during fixture setup so other tests still run.
        if parameters is not None:
            metafunc.parametrize(fixture, list(parameters), indirect=True)


# Module-specific fixtures override these defaults through pytest's normal lookup.
run_module = pytest.fixture(name="run_module")(_unimplemented_fixture)
existing_resource = pytest.fixture(name="existing_resource")(_unimplemented_fixture)
missing_resource = pytest.fixture(name="missing_resource")(_unimplemented_fixture)
create_method = pytest.fixture(name="create_method")(_unimplemented_fixture)
update_method = pytest.fixture(name="update_method")(_unimplemented_fixture)
delete_method = pytest.fixture(name="delete_method")(_unimplemented_fixture)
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
