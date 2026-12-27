import pytest


class ResourceCheckModeMixin:
    def test_check_mode_create(
        self,
        run_module,
        missing_resource,
        required_parameters,
        lookup_call,
        resource_key,
    ):
        """Predict creation without issuing a write."""
        # Arrange
        options = {**required_parameters, "_ansible_check_mode": True}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        assert self.api.mock_calls == [lookup_call]
        assert resource_key not in result

    def test_check_mode_update(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameter,
        lookup_call,
        resource_key,
        expected_check_mode_resource,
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
        assert self.api.mock_calls == [lookup_call]
        for key, value in expected_check_mode_resource.items():
            assert result[resource_key][key] == value

    def test_check_mode_delete(
        self,
        run_module,
        existing_resource,
        required_parameters,
        lookup_call,
        resource_key,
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
        assert self.api.mock_calls == [lookup_call]
        assert resource_key not in result

    @pytest.mark.parametrize("include_optional", [False, True], ids=["required-only", "matching"])
    def test_check_mode_present_and_matches(
        self,
        include_optional,
        run_module,
        existing_resource,
        required_parameters,
        matching_parameters,
        lookup_call,
        resource_key,
        expected_check_mode_resource,
    ):
        """Report no change or writes for a matching resource."""
        # Arrange
        options = {
            **required_parameters,
            **(matching_parameters if include_optional else {}),
            "_ansible_check_mode": True,
        }

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        assert self.api.mock_calls == [lookup_call]
        for key, value in expected_check_mode_resource.items():
            assert result[resource_key][key] == value

    def test_check_mode_absent_and_missing(
        self,
        run_module,
        missing_resource,
        required_parameters,
        lookup_call,
        resource_key,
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
        assert self.api.mock_calls == [lookup_call]
        assert resource_key not in result
