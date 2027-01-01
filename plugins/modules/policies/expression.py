#!/usr/bin/python
# See expression.yml for full module documentation

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule

try:
    from authentik_client import (
        ExpressionPolicyRequest,
        PatchedExpressionPolicyRequest,
    )
except ImportError:
    ExpressionPolicyRequest = None
    PatchedExpressionPolicyRequest = None


MODULE_ARGS = {
    "name": {"type": "str", "required": True},
    "expression": {"type": "str", "required": False},
    "execution_logging": {"type": "bool", "required": False},
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikExpressionPolicyModule(AuthentikBaseModule):
    RESOURCE_NAME = "policy"

    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True,
        )

    def get_resource(self):
        response = self.client.policies.policies_expression_list(
            name=self.params["name"],
        )

        if len(response.results) == 0:
            return None

        if len(response.results) > 1:
            self.fail(
                f"Multiple expression policies found with name '{self.params['name']}'"
            )

        return response.results[0]

    def create_resource(self):
        if not self.params["expression"]:
            self.fail("expression is required when creating an expression policy")

        kwargs = {
            "name": self.params["name"],
            "expression": self.params["expression"],
        }
        if self.params["execution_logging"] is not None:
            kwargs["execution_logging"] = self.params["execution_logging"]

        request = ExpressionPolicyRequest(**kwargs)
        return self.client.policies.policies_expression_create(
            expression_policy_request=request
        )

    def update_resource(self, current, changes):
        request = PatchedExpressionPolicyRequest(**changes)
        return self.client.policies.policies_expression_partial_update(
            policy_uuid=current.pk,
            patched_expression_policy_request=request,
        )

    def delete_resource(self, current):
        self.client.policies.policies_expression_destroy(
            policy_uuid=current.pk,
        )

    def desired_state(self):
        return {
            "name": self.params["name"],
            "expression": self.params["expression"],
            "execution_logging": self.params["execution_logging"],
        }


def main():
    AuthentikExpressionPolicyModule()


if __name__ == "__main__":
    main()
