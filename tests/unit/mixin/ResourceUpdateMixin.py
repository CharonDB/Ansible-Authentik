import pytest


class ResourceUpdateMixin:

    def test_update_parameter(
        self,
        run_module,
        existing_resource,
        required_parameters,
        update_parameter,
        update_method,
    ):
        """Update an individual parameter on an existing resource."""
        # Arrange
        options = {**required_parameters, **update_parameter}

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

        payload = request.model_dump(mode="json", exclude_unset=True) ## exclude_unset: we want to exclude fields that weren't explicitly set

        assert payload == update_parameter

    @pytest.mark.skip(reason="Pending implementation")
    def test_update_multiple_parameters(self, run_module, existing_resource, update_parameters):
        """Apply multiple changes in a single update request."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_update_preserves_other_parameters(self, run_module, existing_resource, update_parameters):
        """Preserve omitted fields that have no managed default."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_update_only_differing_fields(self, run_module, existing_resource, update_parameters):
        """Exclude supplied values that already match from the patch."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_present_and_matches(self, run_module, existing_resource):
        """Report no change and perform no writes for a matching resource."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_parameter_idempotency(self, run_module, existing_resource, update_parameters):
        """Reapply each update against the updated state and verify no further writes."""
        ...
