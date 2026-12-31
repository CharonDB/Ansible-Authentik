import pytest
from authentik_client import AdminApi, UsageEnum

from plugins.lookup.admin import file
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupValidationMixin,
)


class FileLookupConfig(BaseLookupTests):
    MODULE = file
    DOMAIN = "admin"
    API_CLASS = AdminApi
    LIST_OPERATION = "admin_file_list"

    @pytest.fixture(
        params=[
            ([" "], {}),
            (["logo"], {"search": "logo"}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture
    def lookup_filters(self):
        return ["Logo"], {"manageable_only": False}, {"search": "logo", "manageable_only": False}


class TestFileLookupErrors(FileLookupConfig, LookupErrorMixin):
    pass


class TestFileLookupValidation(FileLookupConfig, LookupValidationMixin):
    pass


class TestFileLookupFilters(FileLookupConfig, LookupFilterMixin):
    @pytest.mark.parametrize("name", [None, "Test Resource", "Test"])
    def test_file_filters(self, mock_response, name):
        mock_response(self.api, self.LIST_OPERATION)
        result = self.run_lookup(name=name, usage="media", manageable_only=False)[0]
        assert [item["name"] for item in result] == ([] if name == "Test" else ["Test Resource"])
        assert self.api.admin_file_list.call_args.kwargs["usage"] is UsageEnum.MEDIA
        self.api.admin_file_list.assert_called_once_with(
            usage="media", manageable_only=False, **({"search": name.lower()} if name else {})
        )
