from unittest.mock import Mock

import pytest
from ansible.errors import AnsibleError
from authentik_client import ApiException

from plugins.lookup.core import user
from tests.unit.plugins.lookup.base import make_lookup
from tests.unit.plugins.lookup.mixin.LookupErrorMixin import DETAIL, public_error


@pytest.mark.parametrize("stage", ["options", "connect", "serialize", "close", "request_and_close"])
def test_failure_during_client_lifecycle(client_factory, stage):
    plugin = make_lookup(user)
    client = client_factory.return_value
    client.core.core_users_list.return_value.results = []
    if stage == "options":
        plugin.set_options.side_effect = AnsibleError(DETAIL)
    elif stage == "connect":
        client_factory.side_effect = RuntimeError(DETAIL)
    elif stage == "serialize":
        plugin.serialize_results = Mock(side_effect=RuntimeError(DETAIL))
    else:
        client.close.side_effect = RuntimeError(DETAIL)
        if stage == "request_and_close":
            client.core.core_users_list.side_effect = ApiException(status=403, reason=DETAIL)
    message = public_error(plugin)
    if stage == "options":
        client_factory.assert_not_called()
    if stage in ("options", "connect"):
        client.close.assert_not_called()
    else:
        client.close.assert_called_once_with()
    if stage == "request_and_close":
        assert "HTTP 403" in message
    if stage == "close":
        assert "Unable to close" in message


@pytest.mark.parametrize("count", [0, 2])
def test_group_reference_error_omits_input(client_factory, count):
    client = client_factory.return_value
    client.core.core_groups_list.return_value.results = [Mock()] * count
    assert "missing or ambiguous" in public_error(make_lookup(user, groups=[DETAIL]))
    client.core.core_users_list.assert_not_called()
    client.close.assert_called_once_with()


def test_non_numeric_status_is_never_echoed(client_factory):
    client = client_factory.return_value
    client.core.core_users_list.side_effect = ApiException(status=DETAIL)
    assert public_error(make_lookup(user)) == "User lookup failed"
