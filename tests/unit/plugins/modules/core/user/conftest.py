from unittest.mock import call

import pytest
from authentik_client import PatchedUserRequest, UserRequest

from plugins.modules.core import user

USERNAME = "alice"


@pytest.fixture
def module_main():
    return user.main


@pytest.fixture
def resource_listing(sdk, mock_response, lookup_operation):
    api, _ = sdk
    listing = mock_response(api, lookup_operation)
    listing.results[0].username = USERNAME
    listing.results[0].pk = 42
    return listing


@pytest.fixture
def ambiguous_resource(resource_listing):
    resource_listing.results.append(resource_listing.results[0].model_copy(update={"pk": 43}))


@pytest.fixture
def ambiguous_resource_message():
    return f"Multiple users found with username '{USERNAME}'"


@pytest.fixture
def delete_parameters(resource_listing):
    return {"id": resource_listing.results[0].pk}


@pytest.fixture
def persist_update(resource_listing, update_method):
    def apply_update(*, id, patched_user_request):
        changes = patched_user_request.model_dump(exclude_unset=True)

        updated = resource_listing.results[0].model_copy(update=changes)
        resource_listing.results[0] = updated

        return updated

    update_method.side_effect = apply_update


@pytest.fixture
def resource_key():
    return "user"


@pytest.fixture
def expected_check_mode_resource(resource_listing):
    return {"pk": resource_listing.results[0].pk, "is_active": True}


@pytest.fixture
def create_call():
    return call.core_users_create(
        user_request=UserRequest(
            username=USERNAME, name=USERNAME, is_active=True, groups=[], attributes={}
        )
    )


@pytest.fixture
def update_call(resource_listing, update_parameters):
    return call.core_users_partial_update(
        id=resource_listing.results[0].pk,
        patched_user_request=PatchedUserRequest(**update_parameters),
    )
