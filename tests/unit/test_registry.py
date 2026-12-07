from authentik_client import CoreApi, PaginatedUserList


def test_automatic_model_resolution(mock_api, mock_response):
    """Resolve the SDK response model automatically from the registry."""
    api = mock_api(CoreApi)

    mock_response(api, "core_users_list")

    assert isinstance(
        api.core_users_list(),
        PaginatedUserList,
    )


def test_automatic_empty_response(mock_api, mock_response):
    """Load an empty user-list variant through automatic model resolution."""
    api = mock_api(CoreApi)

    mock_response(
        api,
        "core_users_list",
        variant="empty",
    )

    assert api.core_users_list().results == []
