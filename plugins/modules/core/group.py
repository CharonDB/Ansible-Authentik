#!/usr/bin/python
# See group.yml for full module documentation


try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_group_utils import (
        resolve_group_references,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule
    from plugins.module_utils.authentik_group_utils import resolve_group_references


try:
    from authentik_client import GroupRequest, PatchedGroupRequest
except ImportError:
    # AuthentikBaseModule.__init__ already fails the module cleanly if the
    # authentik_client library is missing, before create_resource/update_resource
    # ever run - this just keeps the module importable for documentation tooling.
    GroupRequest = None
    PatchedGroupRequest = None


MODULE_ARGS = {
    "name": {"type": "str", "required": True},
    "is_superuser": {"type": "bool", "required": False, "default": False},
    "parents": {"type": "list", "elements": "str", "required": False},
    "users": {"type": "list", "elements": "int", "required": False},
    "attributes": {"type": "dict", "required": False},
    "roles": {"type": "list", "elements": "str", "required": False},
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikGroupModule(AuthentikBaseModule):
    RESOURCE_NAME = "group"

    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True,
        )

    def get_resource(self):
        response = self.client.core.core_groups_list(
            name=self.params["name"],
        )

        if len(response.results) == 0:
            return None

        if len(response.results) > 1:
            self.fail(f"Multiple groups found with name '{self.params['name']}'")

        return response.results[0]

    def create_resource(self):
        request = GroupRequest(
            name=self.params["name"],
            is_superuser=self.params["is_superuser"],
            parents=resolve_group_references(self.client.core, self.params["parents"]) or [],
            users=self.params["users"] or [],
            attributes=self.params["attributes"] or {},
            roles=self.params["roles"] or [],
        )

        return self.client.core.core_groups_create(group_request=request)

    def update_resource(self, current, changes):
        request = PatchedGroupRequest(**changes)

        return self.client.core.core_groups_partial_update(
            group_uuid=current.pk,
            patched_group_request=request,
        )

    def delete_resource(self, current):
        self.client.core.core_groups_destroy(group_uuid=current.pk)

    def desired_state(self):
        return {
            "name": self.params["name"],
            "is_superuser": self.params["is_superuser"],
            "parents": resolve_group_references(self.client.core, self.params["parents"]),
            "users": self.params["users"],
            "attributes": self.params["attributes"],
            "roles": self.params["roles"],
        }


def main():
    AuthentikGroupModule()


if __name__ == "__main__":
    main()
