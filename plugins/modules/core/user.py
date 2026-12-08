#!/usr/bin/python
# See user.yml for full module documentation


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
    from authentik_client import PatchedUserRequest, UserRequest
except ImportError:
    # AuthentikBaseModule.__init__ already fails the module cleanly if the
    # authentik_client library is missing, before create_resource/update_resource
    # ever run - this just keeps the module importable for documentation tooling.
    UserRequest = None
    PatchedUserRequest = None


MODULE_ARGS = {
    "username": {"type": "str", "required": True},
    "name": {"type": "str", "required": False},
    "email": {"type": "str", "required": False},
    "is_active": {"type": "bool", "required": False, "default": True},
    "groups": {"type": "list", "elements": "str", "required": False},
    "attributes": {"type": "dict", "required": False},
    "path": {"type": "str", "required": False},
    "type": {
        "type": "str",
        "required": False,
        "choices": ["internal", "external", "service_account", "internal_service_account"],
    },
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikUserModule(AuthentikBaseModule):
    RESOURCE_NAME = "user"

    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True,
        )

    def get_resource(self):
        response = self.client.core.core_users_list(
            username=self.params["username"],
        )

        if len(response.results) == 0:
            return None

        if len(response.results) > 1:
            self.fail(f"Multiple users found with username '{self.params['username']}'")

        return response.results[0]

    def create_resource(self):
        request = UserRequest(
            username=self.params["username"],
            name=self.params["name"] or self.params["username"],
            email=self.params["email"],
            is_active=self.params["is_active"],
            groups=resolve_group_references(self.client.core, self.params["groups"]) or [],
            attributes=self.params["attributes"] or {},
            path=self.params["path"],
            type=self.params["type"],
        )

        return self.client.core.core_users_create(user_request=request)

    def update_resource(self, current, changes):
        request = PatchedUserRequest(**changes)

        return self.client.core.core_users_partial_update(
            id=current.pk,
            patched_user_request=request,
        )

    def delete_resource(self, current):
        self.client.core.core_users_destroy(id=current.pk)

    def desired_state(self):
        return {
            "username": self.params["username"],
            "name": self.params["name"],
            "email": self.params["email"],
            "is_active": self.params["is_active"],
            "groups": resolve_group_references(self.client.core, self.params["groups"]),
            "attributes": self.params["attributes"],
            "path": self.params["path"],
            "type": self.params["type"],
        }


def main():
    AuthentikUserModule()


if __name__ == "__main__":
    main()
