class ResourceListLookupMixin:
    def test_ambiguous_resource_stops_without_mutation(
        self,
        run_module,
        required_parameters,
        ambiguous_resource,
        ambiguous_resource_message,
        lookup_call,
    ):
        """Reject multiple lookup matches without modifying any resource."""
        result = run_module(**required_parameters, expected_code=1)

        assert result["msg"] == ambiguous_resource_message
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()
