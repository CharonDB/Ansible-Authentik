import pytest


class BaseModuleTests:

    @pytest.fixture(autouse=True)
    def setup_sdk(self, sdk):
        self.api, self.client_class = sdk