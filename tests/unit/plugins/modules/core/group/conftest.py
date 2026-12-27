from unittest.mock import call
from uuid import UUID

import pytest
from authentik_client import GroupRequest, PatchedGroupRequest

from plugins.modules.core import group


@pytest.fixture
def module_main():
    return group.main


@pytest.fixture
def resource_key():
    return "group"


@pytest.fixture
def resource_listing(sdk, mock_response, lookup_operation, required_parameters):
    api, _ = sdk
    listing = mock_response(api, lookup_operation)
    current = listing.results[0]
    current.name = required_parameters["name"]
    # Keep the managed group distinct from its parent in the sample response.
    current.pk = UUID("00000000-0000-4000-8000-000000000003")
    return listing


@pytest.fixture
def ambiguous_resource(resource_listing):
    duplicate = resource_listing.results[0].model_copy(
        update={"pk": UUID("00000000-0000-4000-8000-000000000004")}
    )
    resource_listing.results.append(duplicate)


@pytest.fixture
def ambiguous_resource_message(required_parameters):
    return f"Multiple groups found with name '{required_parameters['name']}'"


@pytest.fixture
def delete_parameters(resource_listing):
    return {"group_uuid": resource_listing.results[0].pk}


@pytest.fixture
def persist_update(resource_listing, update_method):
    def apply_update(*, group_uuid, patched_group_request):
        current = resource_listing.results[0]
        assert group_uuid == current.pk
        changes = patched_group_request.model_dump(exclude_unset=True)
        resource_listing.results[0] = current.model_copy(update=changes)
        return resource_listing.results[0]

    update_method.side_effect = apply_update


@pytest.fixture
def expected_check_mode_resource(resource_listing):
    current = resource_listing.results[0]
    return {"pk": str(current.pk), "is_superuser": current.is_superuser}


@pytest.fixture
def create_call(required_parameters):
    return call.core_groups_create(
        group_request=GroupRequest(
            **required_parameters, is_superuser=False, parents=[], users=[], attributes={}, roles=[]
        )
    )


@pytest.fixture
def update_call(resource_listing, update_parameters):
    return call.core_groups_partial_update(
        group_uuid=resource_listing.results[0].pk,
        patched_group_request=PatchedGroupRequest(**update_parameters),
    )
