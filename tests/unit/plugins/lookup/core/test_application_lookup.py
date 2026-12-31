import pytest
from authentik_client import CoreApi

from plugins.lookup.core import application
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
)


class ApplicationLookupConfig(BaseLookupTests):
    MODULE = application
    DOMAIN = "core"
    API_CLASS = CoreApi
    LIST_OPERATION = "core_applications_list"
    RETRIEVE_OPERATION = "core_applications_retrieve"
    ERROR_OPERATION = RETRIEVE_OPERATION
    ERROR_TERMS = ("portal",)

    @pytest.fixture(
        params=[
            (["portal"], {"slug": "duplicate"}),
            ([], {"slug": "portal", "page": 1}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture
    def lookup_filters(self):
        return (
            [],
            {"search": "portal", "ordering": "name"},
            {"search": "portal", "ordering": "name"},
        )


class TestApplicationLookupErrors(ApplicationLookupConfig, LookupErrorMixin):
    pass


class TestApplicationLookupPagination(ApplicationLookupConfig, LookupPaginationMixin):
    pass


class TestApplicationLookupValidation(ApplicationLookupConfig, LookupValidationMixin):
    pass


class TestApplicationLookupRetrieve(ApplicationLookupConfig):
    def test_application_by_slug(self, mock_response):
        obj = mock_response(self.api, self.RETRIEVE_OPERATION)
        assert self.run_lookup([obj.slug])[0][0]["slug"] == obj.slug
        self.api.core_applications_retrieve.assert_called_once_with(slug=obj.slug)


class TestApplicationLookupFilters(ApplicationLookupConfig, LookupFilterMixin):
    @pytest.mark.parametrize("all_pages", [False, True])
    @pytest.mark.parametrize("name", ["Test Resource", "missing"])
    def test_application_name_excludes_unrelated_results(self, mock_response, name, all_pages):
        page = mock_response(self.api, self.LIST_OPERATION)
        page.pagination.next = 0
        page.results.append(page.results[0].model_copy(update={"name": "Unrelated"}))
        result = self.run_lookup(name=name, all_pages=all_pages)[0]
        assert [app["name"] for app in result] == ([] if name == "missing" else [name])
        self.api.core_applications_list.assert_called_once_with(name=name)
