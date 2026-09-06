#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

import authentik_client
import json

try:
    from ansible_collections.authentik.authentik.plugins.module_utils.base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.base_module import AuthentikBaseModule

__metaclass__ = type

AUTHENTIK_RESOURCE = "user"
DOCUMENTATION = """
---
module: user
short_description: Manage users in Authentik
description:
    - Create, update and delete users in Authentik.
version_added: "2024.12.3"
author:
    - Charon De Beukelaer (@charondb)
requirements:
    - authentik_client
notes:
    - Check mode is not supported.
    - This module requires access to an Authentik instance with appropriate API permissions.
    - Uses the /core/users API endpoints to manage user objects.
extends_documentation_fragment:
    - authentik.authentik.base.PROVIDER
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
        description: List of group UUIDs the user should belong to.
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
REQUIRED_IF = [("state", "present", ["username"])]

class AuthentikUserModule(AuthentikBaseModule):
    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True,
        )
    
    def exec_module(self, **kwargs):
        current = self.get_user()

        if self.params["state"] == "absent":
            return self.ensure_absent(current)

        return self.ensure_present(current)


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
        response = self.client.core.core_users_list(
            username=self.params["username"]
        )

        if not response.results:
            return None

        if len(response.results) > 1:
            self.fail("Multiple users matched")

        return response.results[0]

    def delete_resource(self, current):
        self.client.core.core_users_destroy(
            id=current.pk
        )

    def update_resource(self, current):
        desired = self.desired_state()

        # Later replace this with shared diff logic.
        changes = {}

        for key, value in desired.items():
            if value is None:
                continue

            current_value = getattr(current, key, None)

            if current_value != value:
                changes[key] = value

        if not changes:
            return {
                "changed": False,
                "user": current.to_dict(),
            }

        if self.check_mode:
            return {
                "changed": True,
                "user": current.to_dict(),
            }

        updated = ...

        return {
            "changed": True,
            "user": updated.to_dict(),
        }

    def desired_state(self):
        return {
            "username": self.params["username"],
            "name": self.params["name"],
            "email": self.params["email"],
            "is_active": self.params["is_active"],
        }