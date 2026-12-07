import pytest
from authentik_client import (
    Group,
    PaginatedGroupList,
    PaginatedUserList,
    User,
)


@pytest.mark.parametrize(
    "operation,model,status",
    [
        ("core_users_list", PaginatedUserList, 200),
        ("core_users_retrieve", User, 200),
        ("core_groups_list", PaginatedGroupList, 200),
        ("core_groups_retrieve", Group, 200),
    ],
)
def test_fixture_compatibility(
    load_response,
    operation,
    model,
    status,
):
    """Deserialize user and group response fixtures into their SDK models."""
    response = load_response(
        operation,
        status=status,
        model=model,
    )

    assert isinstance(response, model)


def test_empty_user_list(load_response):
    """Load an empty user-list fixture with no results."""
    response = load_response(
        "core_users_list",
        model=PaginatedUserList,
        variant="empty",
    )

    assert response.results == []
