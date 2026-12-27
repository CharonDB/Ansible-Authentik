import pytest


class ResourceUpdateMixin:
    def _assert_update(self, run_module, update_method, options, expected_changes):
        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is True
        update_method.assert_called_once()

        (request,) = (
            value
            for key, value in update_method.call_args.kwargs.items()
            if key.endswith("_request")
        )

        # Exclude fields that weren't explicitly set
        payload = request.model_dump(mode="json", exclude_unset=True)

        assert payload == expected_changes

    def test_update_parameter(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameter,
        update_method,
    ):
        """Update an individual parameter on an existing resource."""
        options = {**required_parameters, **update_parameter}

        self._assert_update(run_module, update_method, options, update_parameter)

    def test_update_multiple_parameters(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameters,
        update_method,
    ):
        """Apply multiple changes in a single update request."""
        options = {**required_parameters, **update_parameters}

        self._assert_update(run_module, update_method, options, update_parameters)

    def test_update_only_differing_fields(
        self,
        run_module,
        existing_resource,
        required_parameters,
        matching_parameters,
        update_parameter,
        update_method,
    ):
        """Exclude supplied values that already match from the patch."""
        options = {
            **required_parameters,
            **matching_parameters,
            **update_parameter,
        }

        self._assert_update(run_module, update_method, options, update_parameter)

    def test_present_and_matches(
        self,
        run_module,
        existing_resource,
        required_parameters,
        matching_parameters,
        create_method,
        update_method,
        delete_method,
    ):
        """Report no change and perform no writes for a matching resource."""
        # Arrange
        options = {**required_parameters, **matching_parameters}

        # Act
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        create_method.assert_not_called()
        update_method.assert_not_called()
        delete_method.assert_not_called()

    def test_parameter_idempotency(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameter,
        update_method,
        create_method,
        delete_method,
        persist_update,
    ):
        """Reapply an update and verify no further changes occur."""
        # Arrange
        options = {**required_parameters, **update_parameter}

        # First run - apply the change
        self._assert_update(run_module, update_method, options, update_parameter)

        # Second run - verify idempotency
        result = run_module(**options)

        # Assert
        assert result["changed"] is False
        update_method.assert_called_once()
        create_method.assert_not_called()
        delete_method.assert_not_called()