import json
from unittest.mock import call

import pytest
from ansible.module_utils import basic
from authentik_client import PatchedUserRequest, UserRequest

from plugins.modules.core import user

USERNAME = "alice"
SERVER_URL = "https://authentik.example.invalid/api/v3"


@pytest.fixture
def run_user(monkeypatch, capsys, sdk):
    monkeypatch.delenv("AUTHENTIK_SERVER_URL", raising=False)
    monkeypatch.delenv("AUTHENTIK_API_TOKEN", raising=False)

    def run(*, expected_code=0, **overrides):
        args = {
            "server_url": SERVER_URL,
            "api_token": "unit-test-token",
            "username": USERNAME,
            **overrides,
        }
        args = {key: value for key, value in args.items() if value is not None}
        monkeypatch.setattr(
            basic, "_ANSIBLE_ARGS", json.dumps({"ANSIBLE_MODULE_ARGS": args}).encode()
        )
        monkeypatch.setattr(basic, "_ANSIBLE_PROFILE", "legacy")
        with pytest.raises(SystemExit) as termination:
            user.main()
        assert termination.value.code == expected_code
        result = json.loads(capsys.readouterr().out)
        assert result.get("failed", False) is bool(expected_code)
        return result

    return run


@pytest.fixture
def run_module(run_user):
    return run_user


@pytest.fixture
def users(sdk, mock_response, lookup_operation):
    api, _ = sdk
    listing = mock_response(api, lookup_operation)
    listing.results[0].username = USERNAME
    listing.results[0].pk = 42
    return listing


@pytest.fixture
def ambiguous_resource(users):
    users.results.append(users.results[0].model_copy(update={"pk": 43}))
    return users


@pytest.fixture
def ambiguous_resource_message():
    return f"Multiple users found with username '{USERNAME}'"


@pytest.fixture
def existing_resource(sdk, users, mock_response, update_operation):
    api, _ = sdk
    mock_response(api, update_operation)
    return sdk


@pytest.fixture
def missing_resource(sdk, mock_response, lookup_operation, create_operation):
    api, _ = sdk
    mock_response(api, lookup_operation, variant="empty")
    mock_response(api, create_operation, status=201)
    return sdk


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
def delete_parameters(users):
    return {"id": users.results[0].pk}


@pytest.fixture
def persist_update(users, update_method):
    def apply_update(*, id, patched_user_request):
        changes = patched_user_request.model_dump(exclude_unset=True)

        updated = users.results[0].model_copy(update=changes)
        users.results[0] = updated

        return updated

    update_method.side_effect = apply_update


@pytest.fixture
def lookup_operation():
    return "core_users_list"


@pytest.fixture
def create_operation():
    return "core_users_create"


@pytest.fixture
def update_operation():
    return "core_users_partial_update"


@pytest.fixture
def delete_operation():
    return "core_users_destroy"


@pytest.fixture
def resource_key():
    return "user"


@pytest.fixture
def lookup_call():
    return call.core_users_list(username=USERNAME)


@pytest.fixture
def expected_check_mode_resource(users):
    return {"pk": users.results[0].pk, "is_active": True}


@pytest.fixture
def create_call():
    return call.core_users_create(
        user_request=UserRequest(
            username=USERNAME, name=USERNAME, is_active=True, groups=[], attributes={}
        )
    )


@pytest.fixture
def update_call(users, update_parameters):
    return call.core_users_partial_update(
        id=users.results[0].pk, patched_user_request=PatchedUserRequest(**update_parameters)
    )


@pytest.fixture
def delete_call(delete_parameters):
    return call.core_users_destroy(**delete_parameters)
