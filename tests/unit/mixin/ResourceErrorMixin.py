import pytest


class ResourceErrorMixin:

    @pytest.mark.skip(reason="Pending implementation")
    def test_lookup_api_errors(self, run_module, sdk, mock_error):
        """Report lookup failures and prevent subsequent writes."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_mutation_api_errors(self, run_module, sdk, mock_error):
        """Report errors returned by create, update and delete requests."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_transport_errors(self, run_module, sdk):
        """Report connection failures and timeouts through the module result."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_client_configuration_error(self, run_module, sdk):
        """Report client configuration failures before any API requests."""
        ...
