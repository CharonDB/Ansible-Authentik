import pytest


class ResourceCheckModeMixin:

    def test_check_mode_create(
        self,
        run_module,
        missing_resource,
        required_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Predict creation without issuing a write."""
        # Arrange
        options = {**required_parameters, "_ansible_check_mode": True}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()

    def test_check_mode_update(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameter,
        create_method,
        update_method,
        delete_method,
    ):
        """Predict an update without issuing a write."""
        # Arrange
        options = {
            **required_parameters,
            **update_parameter,
            "_ansible_check_mode": True,
        }

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()

    def test_check_mode_delete(
        self,
        run_module,
        existing_resource,
        required_parameters,
        delete_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Predict deletion without issuing a write."""
        # Arrange
        options = {
            **required_parameters,
            "state": "absent",
            "_ansible_check_mode": True,
        }

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()

    def test_check_mode_present_and_matches(
        self,
        run_module,
        existing_resource,
        required_parameters,
        matching_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Report no change or writes for a matching resource."""
        # Arrange
        options = {
            **required_parameters,
            **matching_parameters,
            "_ansible_check_mode": True,
        }

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()

    def test_check_mode_absent_and_missing(
        self,
        run_module,
        missing_resource,
        required_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Report no change or writes for an already absent resource."""
        # Arrange
        options = {
            **required_parameters,
            "state": "absent",
            "_ansible_check_mode": True,
        }

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()