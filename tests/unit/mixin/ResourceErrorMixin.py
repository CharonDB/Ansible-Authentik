import pytest
from urllib3.exceptions import NewConnectionError, ReadTimeoutError

from plugins.module_utils import authentik_base_module as base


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
        resource_key,
        lookup_operation,
        lookup_call,
        mock_error,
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
        assert resource_key not in result
        assert result["msg"] == f"Unexpected error: {error}"
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()

    @pytest.mark.parametrize(
        ("operation", "status", "reason"),
        [
            ("create", 400, "Bad Request"),
            ("update", 400, "Bad Request"),
            ("delete", 404, "Not Found"),
        ],
    )
    def test_mutation_api_errors(
        self,
        request,
        run_module,
        required_parameters,
        resource_key,
        update_parameters,
        lookup_call,
        mock_error,
        operation,
        status,
        reason,
    ):
        """Report errors returned by create, update and delete requests."""
        # Arrange
        options = {**required_parameters}

        if operation == "create":
            request.getfixturevalue("missing_resource")
            options = request.getfixturevalue("create_parameters")
        else:
            request.getfixturevalue("existing_resource")

        if operation == "update":
            options.update(update_parameters)
        elif operation == "delete":
            options["state"] = "absent"

        mutation_call = request.getfixturevalue(f"{operation}_call")
        mutation_operation = request.getfixturevalue(f"{operation}_operation")

        error = mock_error(
            self.api,
            mutation_operation,
            status=status,
            reason=reason,
        )

        # Act
        result = run_module(**options, expected_code=1)

        # Assert
        assert resource_key not in result
        assert result["msg"] == f"Unexpected error: {error}"
        assert self.api.mock_calls == [lookup_call, mutation_call]
        self.client_class.return_value.close.assert_called_once_with()

    @pytest.mark.parametrize(
        "error",
        [
            NewConnectionError(None, "Connection refused"),
            ReadTimeoutError(None, "/api/v3/", "Read timed out"),
        ],
        ids=["connection-refused", "read-timeout"],
    )
    def test_transport_errors(
        self,
        run_module,
        required_parameters,
        resource_key,
        lookup_operation,
        lookup_call,
        error,
    ):
        """Report connection failures and timeouts through the module result."""
        # Arrange
        lookup_method = getattr(self.api, lookup_operation)
        lookup_method.side_effect = error

        # Act
        result = run_module(**required_parameters, expected_code=1)

        # Assert
        assert resource_key not in result
        assert result["msg"] == f"Unexpected error: {error}"
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()

    def test_client_configuration_error(
        self,
        run_module,
        required_parameters,
        resource_key,
    ):
        """Report client configuration failures before any API requests."""
        # Arrange
        error = base.AuthentikClientError("Failed to initialize client")
        self.client_class.side_effect = error

        # Act
        result = run_module(**required_parameters, expected_code=1)

        # Assert
        assert resource_key not in result
        assert result["msg"] == str(error)
        self.client_class.assert_called_once()
        self.client_class.return_value.close.assert_not_called()
        assert self.api.mock_calls == []

    def test_lookup_404_treated_as_not_found(
        self,
        run_module,
        create_parameters,
        mock_error,
        missing_resource,
        lookup_operation,
        lookup_call,
        create_call,
        resource_key,
    ):
        """Create a resource when lookup reports it as missing."""
        mock_error(self.api, lookup_operation, status=404, reason="Not Found")

        result = run_module(**create_parameters)

        assert result["changed"] is True
        assert resource_key in result
        assert self.api.mock_calls == [lookup_call, create_call]
        self.client_class.return_value.close.assert_called_once_with()

    def test_ambiguous_resource_stops_without_mutation(
        self,
        run_module,
        required_parameters,
        ambiguous_resource,
        ambiguous_resource_message,
        lookup_call,
    ):
        """Reject multiple lookup matches without modifying any resource."""
        result = run_module(**required_parameters, expected_code=1)

        assert result["msg"] == ambiguous_resource_message
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()