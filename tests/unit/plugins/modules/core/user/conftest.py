from unittest.mock import call

import pytest
from authentik_client import PatchedUserRequest, UserRequest

USERNAME = "alice"


@pytest.fixture
def resource_response(resource_response, required_parameters):
    current = resource_response.results[0]
    current.username = required_parameters["username"]
    current.pk = 42
    return resource_response


@pytest.fixture
def ambiguous_resource(resource_response):
    resource_response.results.append(resource_response.results[0].model_copy(update={"pk": 43}))


@pytest.fixture
def ambiguous_resource_message():
    return f"Multiple users found with username '{USERNAME}'"


@pytest.fixture
def delete_parameters(resource_response):
    return {"id": resource_response.results[0].pk}


@pytest.fixture
def persist_update(resource_response, update_method):
    def apply_update(*, id, patched_user_request):
        changes = patched_user_request.model_dump(exclude_unset=True)

        updated = resource_response.results[0].model_copy(update=changes)
        resource_response.results[0] = updated

        return updated

    update_method.side_effect = apply_update


@pytest.fixture
def expected_check_mode_resource(resource_response):
    return {"pk": resource_response.results[0].pk, "is_active": True}


@pytest.fixture
def create_call():
    return call.core_users_create(
        user_request=UserRequest(
            username=USERNAME, name=USERNAME, is_active=True, groups=[], attributes={}
        )
    )


@pytest.fixture
def update_call(resource_response, update_parameters):
    return call.core_users_partial_update(
        id=resource_response.results[0].pk,
        patched_user_request=PatchedUserRequest(**update_parameters),
    )
