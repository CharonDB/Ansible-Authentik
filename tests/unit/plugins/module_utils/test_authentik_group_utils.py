import uuid
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from plugins.module_utils.authentik_group_utils import (
    GroupReferenceError,
    resolve_group_references,
)


def test_resolves_names_and_preserves_uuid_references():
    """Resolve named groups while preserving UUID references."""
    identifier = uuid.uuid4()
    core_api = Mock()
    core_api.core_groups_list.return_value = SimpleNamespace(
        results=[SimpleNamespace(pk=identifier)]
    )

    assert resolve_group_references(core_api, ["admins", str(identifier)]) == [
        str(identifier),
        str(identifier),
    ]
    core_api.core_groups_list.assert_called_once_with(name="admins")


@pytest.mark.parametrize(
    ("results", "message"),
    [
        ([], "No group found"),
        ([object(), object()], "Multiple groups found"),
    ],
)
def test_rejects_missing_or_ambiguous_names(results, message):
    """Reject group names with no matches or multiple matches."""
    core_api = Mock()
    core_api.core_groups_list.return_value = SimpleNamespace(results=results)

    with pytest.raises(GroupReferenceError, match=message):
        resolve_group_references(core_api, ["admins"])
