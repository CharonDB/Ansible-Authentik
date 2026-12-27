import pytest


class ResourceCreateMixin:

    @pytest.mark.skip(reason="Pending implementation")
    def test_create_with_individual_required_parameter(self, run_module, required_parameters):
        """Reject each required input supplied alone when others are required."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_create_missing_required_parameter(self, run_module, required_parameters):
        """Omit each required input in turn and verify creation is blocked."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_create_with_all_required_parameters(self, run_module, missing_resource, required_parameters):
        """Create once with only the required inputs and verify the request."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_create_with_individual_optional_parameter(self, run_module, missing_resource, optional_parameter):
        """Verify each optional input independently in the create request."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_create_with_all_optional_parameters(self, run_module, missing_resource, optional_parameters):
        """Verify all compatible optional inputs together in the create request."""
        ...
