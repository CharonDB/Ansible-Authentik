import pytest


class BaseModuleTests:

    @pytest.fixture(autouse=True)
    def setup_sdk(self, sdk):
        self.api, self.client_class = sdk

    @pytest.fixture
    def required_parameters(self):
        return self.REQUIRED_PARAMETERS

    @pytest.fixture
    def optional_parameters(self):
        return self.OPTIONAL_PARAMETERS

    @pytest.fixture
    def required_parameter(self, request, required_parameters):
        key = request.param
        return {key: required_parameters[key]}

    @pytest.fixture
    def optional_parameter(self, request, optional_parameters):
        key = request.param
        return {key: optional_parameters[key]}