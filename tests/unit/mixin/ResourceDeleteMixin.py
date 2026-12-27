class ResourceDeleteMixin:

    def test_delete_existing_resource(
        self,
        run_module,
        existing_resource,
        required_parameters,
        create_method,
        update_method,
        delete_method,
        delete_parameters,
    ):
        """Delete the identified resource once and report a change."""
        # Arrange
        options = {**required_parameters, "state": "absent"}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        delete_method.assert_called_once_with(**delete_parameters)
        create_method.assert_not_called()
        update_method.assert_not_called()

    def test_delete_missing_resource(
        self,
        run_module,
        missing_resource,
        required_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Report no change and skip writes when the resource is absent."""
        # Arrange
        options = {**required_parameters, "state": "absent"}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        delete_method.assert_not_called()
        create_method.assert_not_called()
        update_method.assert_not_called()
