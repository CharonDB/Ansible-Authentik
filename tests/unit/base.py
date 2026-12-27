import pytest


class BaseModuleTests:

    @pytest.fixture(autouse=True)
    def setup_sdk(self, sdk):
        self.api, self.client_class = sdk

    def test_missing_server_url(self, run_module, sdk):
        # Arrange
        self.api, self.client_class = sdk

        # Act
        result = run_module(server_url=None, expected_code=1)

        # Assert
        assert "server_url" in result["msg"]
        self.client_class.assert_not_called()

    @pytest.mark.parametrize(
        ("options", "expected_ssl"),
        [
            pytest.param({}, True, id="default"),
            pytest.param({"verify_ssl": True}, True, id="enabled"),
            pytest.param({"verify_ssl": False}, False, id="disabled"),
        ],
    )
    def test_verify_ssl(self, run_module, sdk, options, expected_ssl):
        # Arrange
        self.api, self.client_class = sdk

        # Act
        run_module(**options)

        # Assert
        assert self.client_class.call_args.kwargs["verify_ssl"] is expected_ssl

    def test_client_closed(self, run_module, sdk):
        # Arrange
        self.api, self.client_class = sdk

        # Act
        run_module()

        # Assert
        self.client_class.return_value.close.assert_called_once_with()