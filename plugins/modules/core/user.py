#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function


try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_core_domain_module import (
        AuthentikCoreDomainModule,
    )
except ImportError:
    from plugins.module_utils.authentik_core_domain_module import AuthentikCoreDomainModule

try:
    from authentik_client import PatchedUserRequest, UserRequest
except ImportError:
    # AuthentikBaseModule.__init__ already fails the module cleanly if the
    # authentik_client library is missing, before create_resource/update_resource
    # ever run - this just keeps the module importable for documentation tooling.
    UserRequest = None
    PatchedUserRequest = None

__metaclass__ = type

DOCUMENTATION = """
---
module: user
short_description: Manage users in Authentik
description:
    - Create, update and delete users in Authentik.
version_added: "2026.2.3"
author:
    - Charon De Beukelaer (@charondb)
requirements:
    - authentik_client
notes:
    - Check mode is supported.
    - This module requires access to an Authentik instance with appropriate API permissions.
    - Uses the /core/users API endpoints to manage user objects.
extends_documentation_fragment:
    - charondb.authentik.base.PROVIDER
options:
    username:
        description: The unique username for the user.
        type: str
        required: true
    name:
        description: The display name for the user.
        type: str
        required: false
    email:
        description: The email address of the user.
        type: str
        required: false
    is_active:
        description: Whether this user should be treated as active.
        type: bool
        default: true
    groups:
        description: List of groups the user should belong to - each entry can be an exact group name or the group's UUID.
        type: list
        elements: str
        required: false
    attributes:
        description: Custom attributes for the user.
        type: dict
        required: false
    path:
        description: Path the user object is located under.
        type: str
        required: false
    type:
        description: The user type.
        type: str
        choices: [internal, external, service_account, internal_service_account]
        required: false
    state:
        description: Whether the user should exist or not.
        type: str
        choices: [present, absent]
        default: present
"""

EXAMPLES = """
- name: Ensure a user is present
  charondb.authentik.core.user:
    username: jdoe
    name: John Doe
    email: jdoe@example.com
    is_active: true
    state: present

- name: Ensure a user is absent
  charondb.authentik.core.user:
    username: jdoe
    state: absent
"""

RETURN = """
user:
    description: The user object, as returned by the Authentik API.
    type: dict
    returned: when state is present
changed:
    description: Whether any change was made.
    type: bool
    returned: always
"""

MODULE_ARGS = dict(
    username=dict(type="str", required=True),
    name=dict(type="str", required=False),
    email=dict(type="str", required=False),
    is_active=dict(type="bool", required=False, default=True),
    groups=dict(type="list", elements="str", required=False),
    attributes=dict(type="dict", required=False),
    path=dict(type="str", required=False),
    type=dict(
        type="str",
        required=False,
        choices=["internal", "external", "service_account", "internal_service_account"],
    ),
    state=dict(type="str", choices=["present", "absent"], default="present"),
)


class AuthentikUserModule(AuthentikCoreDomainModule):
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
            self.fail(
                f"Multiple users found with username "
                f"'{self.params['username']}'"
            )

        return response.results[0]

    def create_resource(self):
        request = UserRequest(
            username=self.params["username"],
            name=self.params["name"] or self.params["username"],
            email=self.params["email"],
            is_active=self.params["is_active"],
            groups=self.resolve_group_references(self.params["groups"]) or [],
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
        self.client.core.core_users_destroy(
            id=current.pk
        )

    def desired_state(self):
        return {
            "username": self.params["username"],
            "name": self.params["name"],
            "email": self.params["email"],
            "is_active": self.params["is_active"],
            "groups": self.resolve_group_references(self.params["groups"]),
            "attributes": self.params["attributes"],
            "path": self.params["path"],
            "type": self.params["type"],
        }

def main():
    AuthentikUserModule()


if __name__ == "__main__":
    main()
