import traceback

import pytest
from ansible.errors import AnsibleError
from authentik_client import ApiException

from tests.unit.plugins.lookup.base import TOKEN, make_lookup

SECRET = "fixture-client-secret"
BODY = "fixture-private-response"
DETAIL = f"Authorization: Bearer {TOKEN}, client_secret={SECRET}, body={BODY}"


def public_error(plugin, terms=()):
    with pytest.raises(AnsibleError) as caught:
        plugin.run(terms)
    rendered = "".join(traceback.format_exception(caught.value))
    for value in (TOKEN, SECRET, BODY):
        assert value not in rendered
    return str(caught.value)


class LookupErrorMixin:
    ERROR_OPERATION = None
    ERROR_TERMS = ()
    ERROR_OPTIONS = None

    @pytest.mark.parametrize("status", [403, 404, None])
    def test_sdk_failure(self, status):
        plugin = make_lookup(self.MODULE, **(self.ERROR_OPTIONS or {}))
        operation = (
            self.ERROR_OPERATION if self.ERROR_OPERATION is not None else self.LIST_OPERATION
        )
        method = getattr(self.api, operation)
        if status is None:
            error = ValueError(DETAIL)
        else:
            error = ApiException(status=status, reason=DETAIL)
            error.body = DETAIL
        method.side_effect = error
        message = public_error(plugin, self.ERROR_TERMS)
        suffix = f" (HTTP {status})" if status else ""
        assert message == f"{plugin.lookup_name} lookup failed{suffix}"
        method.assert_called_once()
        self.client.close.assert_called_once_with()
