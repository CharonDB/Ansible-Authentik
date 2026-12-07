from unittest.mock import call
from uuid import UUID

import pytest
from authentik_client import PatchedUserRequest, UserRequest

USERNAME = "alice"
SERVER_URL = "https://authentik.example.invalid/api/v3"
GROUP_ID = "00000000-0000-4000-8000-000000000002"


def test_create_without_optional_parameters(run_user, sdk, mock_response):
    """Create a missing user with default values and report the created user."""
    ## Create mock SDK and responses
    api, client_class = sdk
    mock_response(api, "core_users_list", variant="empty")
    created = mock_response(api, "core_users_create", status=201)
    created.username = created.name = USERNAME
    created.groups = []

    ## Run the module with the prepared arguments and capture the result
    result = run_user(verify_ssl=False)

    ## Verify the authentik client call
    client_class.assert_called_once_with(host=SERVER_URL, token="unit-test-token", verify_ssl=False)
    client_class.return_value.close.assert_called_once_with()

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    assert result["user"]["pk"] == created.pk
    assert result["user"]["username"] == USERNAME
    assert result["user"]["name"] == USERNAME
    assert result["user"]["is_active"] is True
    assert result["user"]["groups"] == []
    assert result["user"]["attributes"] == {}
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_users_create(
            user_request=UserRequest(
                username=USERNAME,
                name=USERNAME,
                is_active=True,
                groups=[],
                attributes={},
            )
        ),
    ]


def test_create_with_optional_fields_and_mixed_group_references(run_user, sdk, mock_response):
    """Create a user with optional fields and resolve group names and UUIDs."""
    ## Create mock SDK and responses
    api, _ = sdk
    mock_response(api, "core_users_list", variant="empty")
    groups = mock_response(api, "core_groups_list")
    named_group = groups.results[0]
    created = mock_response(api, "core_users_create", status=201)
    options = {
        "name": "Alice Example",
        "email": "alice@example.invalid",
        "is_active": False,
        "groups": [named_group.name, GROUP_ID],
        "attributes": {"settings": {"theme": "dark"}, "tags": ["staff"]},
        "path": "staff",
        "type": "external",
    }
    resolved_groups = [named_group.pk, UUID(GROUP_ID)]
    created.username = USERNAME
    for field, value in {**options, "groups": resolved_groups}.items():
        setattr(created, field, value)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(**options)

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    assert result["user"]["is_active"] is False
    assert result["user"]["groups"] == [str(group) for group in resolved_groups]
    assert result["user"]["attributes"] == options["attributes"]
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_groups_list(name=named_group.name),
        call.core_users_create(
            user_request=UserRequest(username=USERNAME, **{**options, "groups": resolved_groups})
        ),
    ]


def test_patch_only_differing_fields(run_user, sdk, users, mock_response):
    """Update only fields that differ from the existing user."""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    changes = {
        "name": "Alice Updated",
        "is_active": False,
        "attributes": {"settings": {"theme": "light"}},
        "path": "updated",
        "type": "external",
    }
    current.attributes = {"legacy": True}
    updated = mock_response(api, "core_users_partial_update")
    updated.pk = current.pk
    updated.username = current.username
    updated.email = current.email
    for field, value in changes.items():
        setattr(updated, field, value)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(email=current.email, **changes)

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    assert result["user"]["pk"] == current.pk
    for field, value in changes.items():
        assert result["user"][field] == value
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_users_partial_update(
            id=current.pk, patched_user_request=PatchedUserRequest(**changes)
        ),
    ]


def test_compliant_user_is_a_noop(run_user, sdk, users):
    """Leave a compliant user and its omitted optional fields unchanged. (No Operation)"""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    current.attributes = {"department": "operations"}

    ## Run the module with the prepared arguments and capture the result
    result = run_user()

    ## Verify the result returned by Ansible
    assert result["changed"] is False
    assert result["user"]["pk"] == current.pk
    assert result["user"]["groups"] == [str(group) for group in current.groups]
    assert result["user"]["attributes"] == current.attributes
    assert result["user"]["email"] == current.email
    assert api.mock_calls == [call.core_users_list(username=USERNAME)]


def test_explicit_empty_values_clear_existing_fields(run_user, sdk, users, mock_response):
    """Clear existing optional fields when explicitly given empty values."""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    current.attributes = {"department": "operations"}
    cleared = {"groups": [], "attributes": {}, "email": "", "name": ""}
    updated = mock_response(api, "core_users_partial_update")
    updated.pk = current.pk
    updated.username = USERNAME
    for field, value in cleared.items():
        setattr(updated, field, value)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(**cleared)

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    for field, value in cleared.items():
        assert result["user"][field] == value
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_users_partial_update(
            id=current.pk, patched_user_request=PatchedUserRequest(**cleared)
        ),
    ]


def test_group_update_then_noop_with_uuid(run_user, sdk, users, mock_response):
    """Update a named group and make no further change when given its UUID. (No Operation)"""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    groups = mock_response(api, "core_groups_list")
    group = groups.results[0]
    group.pk = UUID(GROUP_ID)
    updated = mock_response(api, "core_users_partial_update")
    updated.pk = current.pk
    updated.username = USERNAME
    updated.groups = [group.pk]

    ## Run the module with the prepared arguments and capture the result
    first = run_user(groups=[group.name])
    users.results = [updated]
    second = run_user(groups=[GROUP_ID])

    ## Verify the result returned by Ansible
    assert first["changed"] is True
    assert second["changed"] is False
    assert first["user"]["groups"] == second["user"]["groups"] == [GROUP_ID]
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_groups_list(name=group.name),
        call.core_users_partial_update(
            id=current.pk, patched_user_request=PatchedUserRequest(groups=[group.pk])
        ),
        call.core_users_list(username=USERNAME),
    ]


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The resource diff compares group membership as an ordered list.",
)
def test_group_membership_is_unchanged_when_order_differs(run_user, sdk, users, mock_response):
    """Treat the same group membership as unchanged regardless of order."""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    current.groups.append(UUID(GROUP_ID))
    mock_response(api, "core_users_partial_update")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(groups=[str(group) for group in reversed(current.groups)])

    ## Verify the result returned by Ansible
    assert result["changed"] is False
    api.core_users_partial_update.assert_not_called()


def test_omitted_is_active_reactivates_inactive_user(run_user, sdk, users, mock_response):
    """Reactivate an inactive user when is_active is omitted."""
    ## Create mock SDK and responses
    api, _ = sdk
    current = users.results[0]
    current.is_active = False
    updated = mock_response(api, "core_users_partial_update")
    updated.pk = current.pk
    updated.username = USERNAME
    updated.is_active = True

    ## Run the module with the prepared arguments and capture the result
    result = run_user()

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    assert result["user"]["is_active"] is True
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_users_partial_update(
            id=current.pk, patched_user_request=PatchedUserRequest(is_active=True)
        ),
    ]


def test_delete_existing_user(run_user, sdk, users, mock_response):
    """Delete an existing user and report that a change occurred."""
    ## Create mock SDK and responses
    api, _ = sdk
    mock_response(api, "core_users_destroy", status=204)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(state="absent")

    ## Verify the result returned by Ansible
    assert result["changed"] is True
    assert "user" not in result
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_users_destroy(id=users.results[0].pk),
    ]


def test_delete_missing_user_is_noop(run_user, sdk, mock_response):
    """Report no change and make no delete call when the user is missing."""
    ## Create mock SDK and responses
    api, _ = sdk
    mock_response(api, "core_users_list", variant="empty")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(state="absent")

    ## Verify the result returned by Ansible
    assert result["changed"] is False
    assert "user" not in result
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
    ]
