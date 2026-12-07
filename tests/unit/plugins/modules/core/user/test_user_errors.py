from unittest.mock import call

import pytest
from authentik_client import PatchedUserRequest, UserRequest
from urllib3.exceptions import NewConnectionError, ReadTimeoutError

USERNAME = "alice"


@pytest.mark.parametrize(
    ("status", "reason"),
    [
        (401, "Unauthorized"),
        (403, "Forbidden"),
        (404, "Not Found"),
        (429, "Too Many Requests"),
        (500, "Internal Server Error"),
    ],
)
def test_lookup_api_errors(run_user, sdk, mock_error, status, reason):
    """Report lookup API errors and close the client."""
    ## Create mock SDK and responses
    api, client_class = sdk
    error = mock_error(api, "core_users_list", status=status, reason=reason)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1)

    ## Verify the result returned by Ansible
    assert result["msg"] == f"Unexpected error: {error}"
    assert "user" not in result
    assert api.mock_calls == [call.core_users_list(username=USERNAME)]

    ## Verify the authentik client call
    client_class.return_value.close.assert_called_once_with()


@pytest.mark.parametrize(
    ("operation", "status", "reason"),
    [
        ("core_users_create", 400, "Bad Request"),
        ("core_users_partial_update", 400, "Bad Request"),
        ("core_users_destroy", 404, "Not Found"),
    ],
    ids=["create-validation", "patch-validation", "delete-race"],
)
def test_mutation_api_errors(
    run_user, sdk, users, mock_response, mock_error, operation, status, reason
):
    """Report create, update, and delete API errors and close the client."""
    ## Create mock SDK and responses
    api, client_class = sdk
    current = users.results[0]
    error = mock_error(api, operation, status=status, reason=reason)
    if operation == "core_users_create":
        mock_response(api, "core_users_list", variant="empty")
        options = {}
        mutation = call.core_users_create(
            user_request=UserRequest(
                username=USERNAME,
                name=USERNAME,
                is_active=True,
                groups=[],
                attributes={},
            )
        )
    elif operation == "core_users_partial_update":
        options = {"name": "New Name"}
        mutation = call.core_users_partial_update(
            id=current.pk, patched_user_request=PatchedUserRequest(**options)
        )
    else:
        options = {"state": "absent"}
        mutation = call.core_users_destroy(id=current.pk)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1, **options)

    ## Verify the result returned by Ansible
    assert result["msg"] == f"Unexpected error: {error}"
    assert "user" not in result
    assert api.mock_calls == [call.core_users_list(username=USERNAME), mutation]

    ## Verify the authentik client call    
    client_class.return_value.close.assert_called_once_with()


@pytest.mark.parametrize(
    "error",
    [
        NewConnectionError(None, "Connection refused"),
        ReadTimeoutError(None, "/api/v3/core/users/", "Read timed out"),
    ],
    ids=["connection-refused", "read-timeout"],
)
def test_transport_errors(run_user, sdk, error):
    """Report connection and timeout errors and close the client."""
    ## Create mock SDK and responses    
    api, client_class = sdk
    api.core_users_list.side_effect = error

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1)

    ## Verify the result returned by Ansible
    assert result["msg"] == f"Unexpected error: {error}"
    assert api.mock_calls == [call.core_users_list(username=USERNAME)]
    client_class.return_value.close.assert_called_once_with()
