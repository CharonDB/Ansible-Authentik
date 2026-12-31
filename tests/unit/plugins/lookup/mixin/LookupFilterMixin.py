from unittest.mock import call


class LookupFilterMixin:
    def test_filter_forwarding(self, mock_response, lookup_filters):
        """Forward only the expected SDK filters, including explicit false values."""
        terms, options, expected = lookup_filters
        mock_response(self.api, self.LIST_OPERATION, variant="empty")
        assert self.run_lookup(terms, **options) == [[]]
        assert self.api.mock_calls == [getattr(call, self.LIST_OPERATION)(**expected)]
        self.client.close.assert_called_once_with()
