import pytest


class ModuleInitializationMixin:

    def test_client_initialization(self, run_module, sdk):
        # Arrange
        _, client_class = sdk

        # Act
        run_module()

        # Assert
        client_class.assert_called_once_with(
            host="https://authentik.example.invalid/api/v3",
            token="unit-test-token",
            verify_ssl=True,
        )

    def test_client_closed(self, run_module, sdk):
        # Arrange
        _, client_class = sdk

        # Act
        run_module()

        # Assert
        client_class.return_value.close.assert_called_once_with()

    @pytest.mark.skip(reason="Pending implementation")
    def test_missing_server_url(self, run_module, sdk):
        """Reject a missing server URL before initializing the client."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_missing_api_token(self, run_module, sdk):
        """Report the missing token without making an API request."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_verify_ssl(self, run_module, sdk):
        """Pass the default and explicit SSL verification settings to the client."""
        ...
