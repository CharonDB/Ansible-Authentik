from unittest.mock import call
from uuid import UUID

import pytest

from plugins.module_utils import authentik_base_module as base

USERNAME = "alice"
GROUP_ID = "00000000-0000-4000-8000-000000000002"


@pytest.mark.parametrize(
    ("options", "message_parts"),
    [
        ({"username": None}, ("missing required arguments", "username")),
        ({"server_url": None}, ("missing required arguments", "server_url")),
        ({"state": "unknown"}, ("state", "present", "absent", "unknown")),
        ({"type": "unknown"}, ("type", "internal", "external", "unknown")),
        ({"password": "placeholder"}, ("Unsupported parameters", "password")),
    ],
    ids=["username", "server-url", "state", "user-type", "password"],
)
def test_argument_validation_stops_before_sdk(run_user, sdk, options, message_parts):
    """Reject invalid or missing arguments before constructing the SDK client."""
    ## Create mock SDK and responses    
    api, client_class = sdk

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1, **options)

    ## Verify the result returned by Ansible
    for part in message_parts:
        assert part in result["msg"]
    client_class.assert_not_called()
    assert api.mock_calls == []


def test_ambiguous_username_stops_without_mutation(run_user, sdk, users):
    """Reject duplicate username matches without modifying users."""
    ## Create mock SDK and responses    
    api, client_class = sdk
    users.results.append(users.results[0].model_copy(update={"pk": 43}))

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1)

    ## Verify the result returned by Ansible
    assert result["msg"] == "Multiple users found with username 'alice'"
    assert api.mock_calls == [call.core_users_list(username=USERNAME)]

    ## Verify the authentik client call
    client_class.return_value.close.assert_called_once_with()


@pytest.mark.parametrize("matches", [0, 2], ids=["missing", "ambiguous"])
@pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
def test_unresolvable_group_stops_without_mutation(
    run_user, sdk, users, mock_response, matches, exists
):
    """Reject missing or ambiguous groups before creating or updating a user."""
    ## Create mock SDK and responses       
    api, client_class = sdk
    if not exists:
        mock_response(api, "core_users_list", variant="empty")
    groups = mock_response(api, "core_groups_list", variant=None if matches else "empty")
    if matches:
        groups.results[0].name = "staff"
        groups.results.append(groups.results[0].model_copy(update={"pk": UUID(GROUP_ID)}))

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1, groups=["staff"])

    ## Verify the result returned by Ansible
    if matches:
        assert result["msg"] == "Multiple groups found named 'staff' - use its UUID instead."
    else:
        assert result["msg"] == ("No group found named 'staff', and it is not a valid UUID either.")
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_groups_list(name="staff"),
    ]

    ## Verify the authentik client call
    client_class.return_value.close.assert_called_once_with()


def test_client_configuration_error(run_user, sdk):
    """Report client configuration errors without making API calls."""
    ## Create mock SDK and responses       
    api, client_class = sdk
    client_class.side_effect = base.AuthentikClientError("Authentik token must be provided.")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1, api_token=None)

    ## Verify the result returned by Ansible
    assert result["msg"] == "Authentik token must be provided."
    client_class.assert_called_once_with(
        host="https://authentik.example.invalid/api/v3", token=None, verify_ssl=True
    )

    ## Verify the authentik client call
    client_class.return_value.close.assert_not_called()
    assert api.mock_calls == []
