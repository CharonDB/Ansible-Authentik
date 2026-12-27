import pytest


def _module_parameters(cls, name):
    parameters = getattr(cls, name, None)
    if parameters is None:
        raise NotImplementedError(
            f"{cls.__name__}.{name} is not implemented. "
            f"Define {name} as a dictionary on the test class."
        )
    return parameters


class BaseModuleTests:
    @pytest.fixture(autouse=True)
    def setup_sdk(self, sdk):
        self.api, self.client_class = sdk

    @pytest.fixture
    def module_main(self):
        return self.MODULE.main

    @pytest.fixture
    def resource_key(self):
        return self.RESOURCE_KEY

    @pytest.fixture
    def lookup_operation(self):
        return self.LOOKUP_OPERATION

    @pytest.fixture
    def create_operation(self):
        return self.CREATE_OPERATION

    @pytest.fixture
    def update_operation(self):
        return self.UPDATE_OPERATION

    @pytest.fixture
    def delete_operation(self):
        return self.DELETE_OPERATION

    @pytest.fixture
    def required_parameters(self):
        return _module_parameters(type(self), "REQUIRED_PARAMETERS")

    @pytest.fixture
    def create_parameters(self, required_parameters):
        return required_parameters

    @pytest.fixture
    def optional_parameters(self):
        return _module_parameters(type(self), "OPTIONAL_PARAMETERS")

    @pytest.fixture
    def update_parameters(self):
        return _module_parameters(type(self), "UPDATE_PARAMETERS")

    @pytest.fixture
    def matching_parameters(self):
        return _module_parameters(type(self), "MATCHING_PARAMETERS")

    @pytest.fixture
    def required_parameter(self, request, required_parameters):
        key = request.param
        return {key: required_parameters[key]}

    @pytest.fixture
    def optional_parameter(self, request, optional_parameters):
        key = request.param
        return {key: optional_parameters[key]}

    @pytest.fixture
    def update_parameter(self, request, update_parameters):
        key = request.param
        return {key: update_parameters[key]}

    @pytest.fixture
    def invalid_parameters(self):
        return _module_parameters(type(self), "INVALID_PARAMETERS")

    @pytest.fixture
    def invalid_parameter(self, request, invalid_parameters):
        key = request.param
        value, message_parts = invalid_parameters[key]
        return {key: value}, message_parts
