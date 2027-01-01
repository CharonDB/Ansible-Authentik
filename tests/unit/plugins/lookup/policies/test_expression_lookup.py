from uuid import UUID

import pytest
from authentik_client import PoliciesApi

from plugins.lookup.policies import expression
from tests.unit.plugins.lookup.base import BaseLookupTests
from tests.unit.plugins.lookup.mixin import (
    LookupErrorMixin,
    LookupFilterMixin,
    LookupPaginationMixin,
    LookupValidationMixin,
)


class ExpressionPolicyLookupConfig(BaseLookupTests):
    MODULE = expression
    DOMAIN = "policies"
    API_CLASS = PoliciesApi
    LIST_OPERATION = "policies_expression_list"
    RETRIEVE_OPERATION = "policies_expression_retrieve"
    ERROR_OPERATION = RETRIEVE_OPERATION
    ERROR_TERMS = (
        "00000000-0000-4000-8000-000000000001",
    )

    @pytest.fixture(
        params=[
            (["not-a-uuid"], {}),
            ([], {"policy_uuid": "00000000-0000-4000-8000-000000000001", "name": "X"}),
            ([], {"page": 0}),
        ]
    )
    def invalid_lookup(self, request):
        return request.param

    @pytest.fixture
    def lookup_filters(self):
        return (
            [],
            {"name": "Test Resource", "execution_logging": False},
            {"name": "Test Resource", "execution_logging": False},
        )


class TestExpressionPolicyLookupErrors(
    ExpressionPolicyLookupConfig,
    LookupErrorMixin,
):
    pass


class TestExpressionPolicyLookupPagination(
    ExpressionPolicyLookupConfig,
    LookupPaginationMixin,
):
    pass


class TestExpressionPolicyLookupValidation(
    ExpressionPolicyLookupConfig,
    LookupValidationMixin,
):
    pass


class TestExpressionPolicyLookupRetrieve(ExpressionPolicyLookupConfig):
    def test_expression_policy_by_uuid(self, mock_response):
        obj = mock_response(self.api, self.RETRIEVE_OPERATION)
        policy_uuid = str(obj.pk)
        result = self.run_lookup([policy_uuid])[0][0]
        assert result["pk"] == policy_uuid
        self.api.policies_expression_retrieve.assert_called_once_with(
            policy_uuid=UUID(policy_uuid)
        )


class TestExpressionPolicyLookupFilters(
    ExpressionPolicyLookupConfig,
    LookupFilterMixin,
):
    pass
