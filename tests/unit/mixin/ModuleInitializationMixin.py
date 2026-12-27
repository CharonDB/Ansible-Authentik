import pytest


class ModuleInitializationMixin:

    def test_client_initialization(self, run_module, existing_resource):
        # Arrange - the SDK is already set up via the fixture

        # Act
        run_module()

        # Assert
        self.client_class.assert_called_once_with(
            host="https://authentik.example.invalid/api/v3",
            token="unit-test-token",
            verify_ssl=True,
        )

    def test_client_closed(self, run_module, existing_resource):
        # Arrange - the SDK is already set up via the fixture

        # Act
        run_module()

        # Assert
        self.client_class.return_value.close.assert_called_once_with()

    def test_missing_server_url(self, run_module, sdk):
        """Reject a missing server URL before initializing the client."""
        # Arrange - the SDK is already set up via the fixture

        # Act
        result = run_module(server_url=None, expected_code=1)

        # Assert
        assert "missing required arguments" in result["msg"]
        assert "server_url" in result["msg"]
        self.client_class.assert_not_called()

    def test_missing_api_token(self, run_module, sdk):
        """Report the missing token without making an API request."""
        # Arrange - the SDK is already set up via the fixture

        # Act
        result = run_module(api_token=None, expected_code=1)

        # Assert
        assert "Authentik token must be provided." in result["msg"]

        ## The client should have been called once
        self.client_class.assert_called_once()
        assert self.client_class.call_args.kwargs["token"] is None\
        ## However, the API should not have been called
        assert self.api.mock_calls == []

    @pytest.mark.parametrize(
        ("options", "expected_ssl"),
        [
            pytest.param({}, True, id="default"),
            pytest.param({"verify_ssl": True}, True, id="enabled"),
            pytest.param({"verify_ssl": False}, False, id="disabled"),
        ],
    )
    def test_verify_ssl(self, run_module, existing_resource, options, expected_ssl):
        """Pass the default and explicit SSL verification settings to the client."""
        # Arrange - the SDK is already set up via the fixture in BaseModuleTests

        # Act
        run_module(**options)

        # Assert
        assert self.client_class.call_args.kwargs["verify_ssl"] is expected_ssl
        assert self.client_class.return_value.configuration.verify_ssl is expected_ssl
