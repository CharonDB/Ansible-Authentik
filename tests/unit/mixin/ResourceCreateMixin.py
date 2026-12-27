import pytest


class ResourceCreateMixin:

    def test_create_with_required_parameter(self, run_module, missing_resource, required_parameters, create_method):
        """Create a resource only using it's required parameters."""
        # Arrange
        
        # Act
        result = run_module(**required_parameters)

        # Assert
        assert result["changed"] is True
        create_method.assert_called_once()


        (request,) = create_method.call_args.kwargs.values()

        for key, value in required_parameters.items():
            assert getattr(request, key) == value

    def test_create_missing_required_parameter(self, run_module, required_parameters):
        """Reject creation when a required parameter is missing."""
        for parameter in required_parameters:
            # Arrange
            options = {**required_parameters, parameter: None}

            # Act
            result = run_module(**options, expected_code=1)

            # Assert
            assert "missing required arguments" in result["msg"]
            assert parameter in result["msg"]
            self.client_class.assert_not_called()

    def test_create_with_individual_optional_parameter(
        self,
        run_module,
        missing_resource,
        required_parameters,
        optional_parameter,
        create_method,
    ):
        """Verify each optional input independently in the create request."""
        # Arrange
        options = {**required_parameters, **optional_parameter}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        create_method.assert_called_once()

        (request,) = create_method.call_args.kwargs.values()
        payload = request.model_dump(mode="json")

        for key, value in options.items():
            assert payload[key] == value

    def test_create_with_all_optional_parameters(
        self,
        run_module,
        missing_resource,
        required_parameters,
        optional_parameters,
        create_method,
    ):
        """Verify all compatible optional inputs together in the create request."""
        # Arrange
        options = {**required_parameters, **optional_parameters}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        create_method.assert_called_once()

        (request,) = create_method.call_args.kwargs.values()
        payload = request.model_dump(mode="json")

        for key, value in options.items():
            assert payload[key] == value
