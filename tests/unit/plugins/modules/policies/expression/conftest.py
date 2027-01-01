from unittest.mock import call
from uuid import UUID

import pytest
from authentik_client import ExpressionPolicyRequest, PatchedExpressionPolicyRequest

POLICY_UUID = "00000000-0000-4000-8000-000000000001"


@pytest.fixture
def delete_parameters(required_parameters):
    return {"policy_uuid": UUID(POLICY_UUID)}


@pytest.fixture
def expected_check_mode_resource(resource_response):
    policy = resource_response.results[0]
    return {
        "pk": str(policy.pk),
        "name": policy.name,
        "expression": policy.expression,
        "execution_logging": policy.execution_logging,
    }


@pytest.fixture
def create_call(create_parameters):
    return call.policies_expression_create(
        expression_policy_request=ExpressionPolicyRequest(**create_parameters)
    )


@pytest.fixture
def update_call(required_parameters, update_parameters):
    return call.policies_expression_partial_update(
        policy_uuid=UUID(POLICY_UUID),
        patched_expression_policy_request=PatchedExpressionPolicyRequest(
            **update_parameters
        ),
    )


@pytest.fixture
def persist_update(resource_response, update_method):
    def apply_update(*, policy_uuid, patched_expression_policy_request):
        policy = resource_response.results[0]
        for key, value in patched_expression_policy_request.model_dump(
            exclude_unset=True
        ).items():
            setattr(policy, key, value)
        return policy

    update_method.side_effect = apply_update
