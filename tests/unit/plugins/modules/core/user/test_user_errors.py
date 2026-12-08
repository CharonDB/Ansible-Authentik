from unittest.mock import call

import pytest
from authentik_client import PatchedUserRequest, UserRequest
from urllib3.exceptions import NewConnectionError, ReadTimeoutError

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_client import (
        AuthentikClientError,
    )
except ImportError:
    from plugins.module_utils.authentik_client import AuthentikClientError

USERNAME = "alice"


@pytest.mark.parametrize(
    ("status", "reason"),
    [
        (401, "Unauthorized"),
        (403, "Forbidden"),
        (429, "Too Many Requests"),
        (500, "Internal Server Error"),
    ],
)
def test_lookup_api_errors(run_user, sdk, mock_error, status, reason):
    """Report lookup API errors and close the client.
    
    Note: 404 is handled specially by the base module as "resource not found"
    rather than an error, so it's not included in this test.
    """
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


def test_lookup_404_treated_as_not_found(run_user, sdk, mock_response, mock_error):
    """404 on lookup is treated as "resource not found", not an error.
    
    Since state=present by default, the module proceeds to create the user.
    """
    ## Create mock SDK and responses
    api, client_class = sdk
    # Simulate 404 from lookup
    error = mock_error(api, "core_users_list", status=404, reason="Not Found")
    # Mock the create response since lookup returned 404
    mock_response(api, "core_users_create")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=0)

    ## Verify the result indicates creation
    assert result["changed"] is True
    assert "user" in result
    assert api.mock_calls[0] == call.core_users_list(username=USERNAME)
    # Second call should be create, not an error
    assert any(call_obj[0] == "core_users_create" for call_obj in api.mock_calls)

    ## Verify the authentik client call
    client_class.return_value.close.assert_called_once_with()


def test_authentik_client_error(run_user, monkeypatch):
    """Report AuthentikClientError from client initialization."""
    ## Mock the client to raise AuthentikClientError
    error = AuthentikClientError("Failed to initialize client")

    try:
        from ansible_collections.charondb.authentik.plugins.module_utils import (
            authentik_client,
        )
    except ImportError:
        import sys
        authentik_client = sys.modules.get("plugins.module_utils.authentik_client")

    monkeypatch.setattr(authentik_client, "AuthentikClient", side_effect=error)

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1)

    ## Verify the result returned by Ansible
    assert result["msg"] == str(error)
    assert "user" not in result

