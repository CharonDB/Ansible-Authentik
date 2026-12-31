import pytest
from authentik_client import CoreApi

from plugins.lookup.core import user
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
)


class TestUserLookup(
    BaseLookupTests,
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
):
    MODULE = user
    DOMAIN = "core"
    API_CLASS = CoreApi
    LIST_OPERATION = "core_users_list"
    ERROR_OPERATION = LIST_OPERATION

    def check_page_results(self, results, first):
        assert type(results[0]["type"]) is str
        assert results[0]["type"] == "internal"
        assert results[0]["uuid"] == str(first.results[0].uuid)

    @pytest.fixture(
        params=[
            (["alice"], {"username": "bob"}),
            (["a", "b"], {}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture(params=[True, False], ids=["term", "keyword"])
    def lookup_filters(self, request):
        options = {"is_active": False}
        if not request.param:
            options["username"] = "test-user"
        return (
            ["test-user"] if request.param else [],
            options,
            {"username": "test-user", "is_active": False},
        )
