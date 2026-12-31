from unittest.mock import Mock

import pytest
from ansible.errors import AnsibleError

TOKEN = "fixture-api-token"


def make_lookup(module, **options):
    plugin = module.LookupModule()
    plugin.set_options = Mock()
    plugin.get_option = {"server_url": "https://example.invalid", "api_token": TOKEN, **options}.get
    return plugin


class BaseLookupTests:
    @pytest.fixture(autouse=True)
    def setup_lookup(self, client_factory, mock_api):
        self.client = client_factory.return_value
        self.api = mock_api(self.API_CLASS)
        setattr(self.client, self.DOMAIN, self.api)

    def run_lookup(self, terms=(), **options):
        return make_lookup(self.MODULE, **options).run(terms)

    def assert_invalid(self, terms, match=None, **options):
        with pytest.raises(AnsibleError, match=match):
            self.run_lookup(terms, **options)
        assert self.api.mock_calls == []
        self.client.close.assert_called_once_with()
