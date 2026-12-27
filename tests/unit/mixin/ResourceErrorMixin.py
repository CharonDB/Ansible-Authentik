import pytest


class ResourceErrorMixin:

    @pytest.mark.parametrize(
        ("status", "reason"),
        [
            (401, "Unauthorized"),
            (403, "Forbidden"),
            (429, "Too Many Requests"),
            (500, "Internal Server Error"),
        ],
    )
    def test_lookup_api_errors(
        self,
        run_module,
        required_parameters,
        lookup_operation,
        mock_error,
        create_method,
        update_method,
        delete_method,
        status,
        reason,
    ):
        """Report lookup failures and prevent subsequent writes."""
        # Arrange
        error = mock_error(
            self.api,
            lookup_operation,
            status=status,
            reason=reason,
        )

        # Act
        result = run_module(**required_parameters, expected_code=1)

        # Assert
        assert result["msg"] == f"Unexpected error: {error}"
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()
        self.client_class.return_value.close.assert_called_once_with()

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
