import pytest


class ResourceCheckModeMixin:

    @pytest.mark.skip(reason="Pending implementation")
    def test_check_mode_create(self, run_module, missing_resource):
        """Predict creation without issuing a write."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_check_mode_update(self, run_module, existing_resource, update_parameters):
        """Predict an update without issuing a write."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_check_mode_delete(self, run_module, existing_resource):
        """Predict deletion without issuing a write."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_check_mode_present_and_matches(self, run_module, existing_resource):
        """Report no change or writes for a matching resource."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_check_mode_absent_and_missing(self, run_module, missing_resource):
        """Report no change or writes for an already absent resource."""
        ...
