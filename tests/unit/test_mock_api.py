from authentik_client import CoreApi, PaginatedUserList


def test_mock_user_list(mock_api, mock_response):
    """Return a user-list SDK model from the mocked API method."""
    api = mock_api(CoreApi)

    mock_response(
        api,
        "core_users_list",
        model=PaginatedUserList,
    )

    result = api.core_users_list()

    assert isinstance(result, PaginatedUserList)
    api.core_users_list.assert_called_once()
