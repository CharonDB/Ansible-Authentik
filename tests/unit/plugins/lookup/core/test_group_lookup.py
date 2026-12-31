from typing import ClassVar
from uuid import UUID

import pytest
from authentik_client import CoreApi

from plugins.lookup.core import group
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
)


class GroupLookupConfig(BaseLookupTests):
    MODULE = group
    DOMAIN = "core"
    API_CLASS = CoreApi
    LIST_OPERATION = "core_groups_list"
    RETRIEVE_OPERATION = "core_groups_retrieve"
    ERROR_OPERATION = RETRIEVE_OPERATION
    ERROR_OPTIONS: ClassVar = {"group_uuid": "00000000-0000-4000-8000-000000000001"}

    @pytest.fixture(
        params=[
            (["bad"], {}),
            ([str(UUID(int=1))], {"is_superuser": False}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture
    def lookup_filters(self):
        return (
            [],
            {"is_superuser": False, "search": "staff"},
            {"is_superuser": False, "search": "staff"},
        )


class TestGroupLookupErrors(GroupLookupConfig, LookupErrorMixin):
    pass


class TestGroupLookupFilters(GroupLookupConfig, LookupFilterMixin):
    pass


class TestGroupLookupPagination(GroupLookupConfig, LookupPaginationMixin):
    pass


class TestGroupLookupValidation(GroupLookupConfig, LookupValidationMixin):
    pass


class TestGroupLookupRetrieve(GroupLookupConfig):
    def test_group_by_uuid(self, mock_response):
        obj = mock_response(self.api, self.RETRIEVE_OPERATION)
        result = self.run_lookup(group_uuid=str(obj.pk), include_users=False)[0]
        assert result[0]["pk"] == str(obj.pk)
        self.api.core_groups_retrieve.assert_called_once_with(
            group_uuid=UUID(str(obj.pk)), include_users=False
        )
