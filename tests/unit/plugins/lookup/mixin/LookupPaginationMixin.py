from unittest.mock import call

import pytest
from ansible.errors import AnsibleError


class LookupPaginationMixin:
    def check_page_results(self, results, first):
        """Override for plugin-specific serialization checks."""

    @pytest.mark.parametrize(
        "options", [{"all_pages": True}, {"all_pages": False}, {"page": 2, "all_pages": True}]
    )
    def test_pages(self, load_response, options):
        fetch = getattr(self.api, self.LIST_OPERATION)
        first, last = load_response(self.LIST_OPERATION), load_response(self.LIST_OPERATION)
        first.pagination.next = 2.0
        last.pagination.next = 0
        last.results[0].name = "Second"
        fetch.side_effect = [first, last]
        filters = {"page_size": 1, "search": "test"}
        expected = [call(**filters, **({"page": 2} if "page" in options else {}))]
        if options == {"all_pages": True}:
            expected.append(call(page=2, **filters))
        results = self.run_lookup(**options, **filters)[0]
        assert fetch.call_args_list == expected
        assert len(results) == len(expected)
        assert str(results[0]["pk"]) == str(first.results[0].pk)
        self.check_page_results(results, first)
        if len(expected) > 1:
            assert results[-1]["name"] == "Second"

    def test_repeated_page_stops(self, load_response):
        fetch = getattr(self.api, self.LIST_OPERATION)
        fetch.return_value = load_response(self.LIST_OPERATION)
        fetch.return_value.pagination.next = 1
        with pytest.raises(AnsibleError, match="non-advancing"):
            self.run_lookup(all_pages=True)
        fetch.assert_called_once_with()

    def test_empty_page(self, load_response):
        fetch = getattr(self.api, self.LIST_OPERATION)
        fetch.return_value = load_response(self.LIST_OPERATION, variant="empty")
        fetch.return_value.pagination.next = 0
        assert self.run_lookup(all_pages=True) == [[]]
        fetch.assert_called_once_with()

    @pytest.mark.parametrize("key", ["page", "page_size"])
    def test_invalid_page_before_request(self, key):
        self.assert_invalid([], match=key, **{key: 0})
