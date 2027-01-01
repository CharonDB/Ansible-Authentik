from typing import ClassVar

import pytest

from plugins.modules.policies import expression
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import (
    ModuleInitializationMixin,
    ResourceCheckModeMixin,
    ResourceCreateMixin,
    ResourceDeleteMixin,
    ResourceErrorMixin,
    ResourceUpdateMixin,
)


class ExpressionPolicyConfig(BaseModuleTests):
    MODULE = expression
    RESOURCE_KEY = "policy"

    LOOKUP_OPERATION: ClassVar[str] = "policies_expression_list"
    CREATE_OPERATION: ClassVar[str] = "policies_expression_create"
    UPDATE_OPERATION: ClassVar[str] = "policies_expression_partial_update"
    DELETE_OPERATION: ClassVar[str] = "policies_expression_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"name": "Test Resource"}
    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "expression": "return True",
        "execution_logging": True,
    }
    UPDATE_PARAMETERS: ClassVar[dict] = {
        "expression": "return request.user.is_authenticated",
        "execution_logging": True,
    }
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "expression": "test_expression",
        "execution_logging": False,
    }
    INVALID_PARAMETERS: ClassVar[dict] = {
        "execution_logging": ("invalid", ("execution_logging", "bool")),
    }

    @pytest.fixture
    def create_parameters(self, required_parameters):
        return {
            **required_parameters,
            "expression": "return True",
            "execution_logging": True,
        }

    def test_required_expression_for_create(
        self, run_module, missing_resource, lookup_call
    ):
        result = run_module(expected_code=1)
        assert "expression is required" in result["msg"]
        assert self.api.mock_calls == [lookup_call]


class TestExpressionPolicyInitialization(
    ExpressionPolicyConfig,
    ModuleInitializationMixin,
):
    pass


class TestExpressionPolicyCreate(ExpressionPolicyConfig, ResourceCreateMixin):
    pass


class TestExpressionPolicyUpdate(ExpressionPolicyConfig, ResourceUpdateMixin):
    pass


class TestExpressionPolicyDelete(ExpressionPolicyConfig, ResourceDeleteMixin):
    pass


class TestExpressionPolicyCheckMode(
    ExpressionPolicyConfig,
    ResourceCheckModeMixin,
):
    pass


class TestExpressionPolicyErrors(ExpressionPolicyConfig, ResourceErrorMixin):
    pass
