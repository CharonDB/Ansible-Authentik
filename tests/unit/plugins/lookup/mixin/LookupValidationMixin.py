class LookupValidationMixin:
    def test_invalid_selectors(self, invalid_lookup):
        """Reject invalid inputs before submitting any SDK request."""
        terms, options = invalid_lookup
        self.assert_invalid(terms, match=self.VALIDATION_MESSAGE, **options)

    VALIDATION_MESSAGE = None
