import pytest


class ResourceDeleteMixin:

    @pytest.mark.skip(reason="Pending implementation")
    def test_delete_existing_resource(self, run_module, existing_resource):
        """Delete the identified resource once and report a change."""
        ...

    @pytest.mark.skip(reason="Pending implementation")
    def test_delete_missing_resource(self, run_module, missing_resource):
        """Report no change and skip deletion when the resource is absent."""
        ...
