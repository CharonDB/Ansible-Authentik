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

    def test_missing_server_url(self, run_module, sdk):
        """Reject a missing server URL before initializing the client."""
        # Arrange
        _, client_class = sdk

        # Act
        result = run_module(server_url=None, expected_code=1)

        # Assert
        assert "missing required arguments" in result["msg"]
        assert "server_url" in result["msg"]
        client_class.assert_not_called()

    def test_missing_api_token(self, run_module, sdk):
        """Report the missing token without making an API request."""
        # Arrange
        api, client_class = sdk

        # Act
        result = run_module(api_token=None, expected_code=1)

        # Assert
        assert "Authentik token must be provided." in result["msg"]

        ## The client should have been called once
        client_class.assert_called_once()
        assert client_class.call_args.kwargs["token"] is None\
        ## However, the API should not have been called
        assert api.mock_calls == []

    @pytest.mark.skip(reason="Pending implementation")
    def test_verify_ssl(self, run_module, sdk):
        """Pass the default and explicit SSL verification settings to the client."""
        ...
