from unittest.mock import call

import pytest

USERNAME = "alice"


@pytest.mark.parametrize(
    ("exists", "state", "options", "changed"),
    [
        pytest.param(False, "present", {}, True, id="create"),
        pytest.param(True, "present", {"is_active": False}, True, id="update"),
        pytest.param(True, "present", {}, False, id="compliant"),
        pytest.param(True, "absent", {}, True, id="delete"),
        pytest.param(False, "absent", {}, False, id="already-absent"),
    ],
)
def test_check_mode(run_user, sdk, users, mock_response, exists, state, options, changed):
    """Predict create, update, and delete changes without modifying users."""
    ## Create mock SDK and responses
    api, _ = sdk
    if not exists:
        mock_response(api, "core_users_list", variant="empty")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(state=state, _ansible_check_mode=True, **options)

    ## Verify the result returned by Ansible
    assert result["changed"] is changed
    if exists and state == "present":
        assert result["user"]["pk"] == users.results[0].pk
        assert result["user"]["is_active"] is True
    else:
        assert "user" not in result
    assert api.mock_calls == [call.core_users_list(username=USERNAME)]


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Check-mode creation skips validation of named groups.",
)
def test_check_mode_create_fails_for_unknown_group(run_user, sdk, mock_response):
    """Reject an unknown group during check-mode creation."""
    ## Create mock SDK and responses
    api, _ = sdk
    mock_response(api, "core_users_list", variant="empty")
    mock_response(api, "core_groups_list", variant="empty")

    ## Run the module with the prepared arguments and capture the result
    result = run_user(expected_code=1, _ansible_check_mode=True, groups=["missing"])

    ## Verify the result returned by Ansible
    assert result["msg"] == ("No group found named 'missing', and it is not a valid UUID either.")
    assert api.mock_calls == [
        call.core_users_list(username=USERNAME),
        call.core_groups_list(name="missing"),
    ]
