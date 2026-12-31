from unittest.mock import MagicMock

import pytest
from ansible.errors import AnsibleError
from authentik_client import AdminApi

from plugins.lookup.admin import settings
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import LookupErrorMixin, LookupValidationMixin


class SettingsLookupConfig(BaseLookupTests):
    MODULE = settings
    DOMAIN = "admin"
    API_CLASS = AdminApi
    ERROR_OPERATION = "admin_settings_retrieve_without_preload_content"

    @pytest.fixture
    def invalid_lookup(self):
        return ["unexpected"], {}


class TestSettingsLookupErrors(SettingsLookupConfig, LookupErrorMixin):
    pass


class TestSettingsLookupValidation(SettingsLookupConfig, LookupValidationMixin):
    pass


class TestSettingsLookupResponse(SettingsLookupConfig):
    @pytest.mark.parametrize(
        "status,body",
        [(200, b'{"flags":{"flows_continuous_login":false}}'), (403, b"private"), (200, b"[]")],
    )
    def test_settings_response(self, status, body):
        response = MagicMock(status=status)
        response.read.return_value = body
        self.api.admin_settings_retrieve_without_preload_content.return_value = response
        if status == 200 and body.startswith(b"{"):
            assert self.run_lookup()[0] == [{"flags": {"flows_continuous_login": False}}]
        else:
            with pytest.raises(AnsibleError) as error:
                self.run_lookup()
            assert "private" not in str(error.value)
        response.__exit__.assert_called_once()

