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
MODEL = "user"


class AuthentikUserModule(AuthentikBaseModule):

    def _get_user(self, username):
        response = self.manager.core().core_users_list(username=username)
        if response is None:
            return None
        candidates = []
        if isinstance(response, list):
            candidates = response
        elif hasattr(response, "results") and response.results is not None:
            candidates = list(response.results)
        for u in candidates:
            if getattr(u, "username", None) == username:
                return u
        return None

    def ensure_present(self):
        params: dict = self.module.params
        user = self._get_user(params["username"])

        if user is not None:
            changed = False
            update_fields = {
                "name": params.get("name"),
                "email": params.get("email"),
                "is_active": params.get("is_active"),
                "attributes": params.get("attributes"),
                "path": params.get("path"),
                "type": params.get("type"),
            }
            for field, value in update_fields.items():
                if value is not None and getattr(user, field, None) != value:
                    changed = True
                    break
            if params.get("groups") is not None and sorted(
                str(g) for g in getattr(user, "groups", [])
            ) != sorted(params["groups"]):
                changed = True

            if changed:
                request = authentik_client.UserRequest(
                    username=params["username"],
                    name=params.get("name") or user.name,
                    email=params.get("email") if params.get("email") is not None else user.email,
                    is_active=params.get("is_active") if params.get("is_active") is not None else user.is_active,
                    groups=params.get("groups") if params.get("groups") is not None else [str(g) for g in user.groups],
                    attributes=params.get("attributes") if params.get("attributes") is not None else user.attributes,
                    path=params.get("path") if params.get("path") is not None else user.path,
                    type=params.get("type") if params.get("type") is not None else user.type,
                )
                user = self.manager.core().core_users_update(user.pk, request)
            user_data = json.loads(json.dumps(user.to_dict(), default=str))
            return {"changed": changed, "user": user_data}
        else:
            request = authentik_client.UserRequest(
                username=params["username"],
                name=params.get("name") or params["username"],
                email=params.get("email") or "",
                is_active=params.get("is_active") if params.get("is_active") is not None else True,
                groups=params.get("groups") or [],
                attributes=params.get("attributes") or {},
                path=params.get("path") or "users",
                type=params.get("type") or "internal",
            )
            user = self.manager.core().core_users_create(request)
            user_data = json.loads(json.dumps(user.to_dict(), default=str))
            return {"changed": True, "user": user_data}

    def ensure_absent(self):
        params: dict = self.module.params
        user = self._get_user(params["username"])
        if user is not None:
            self.manager.core().core_users_destroy(user.pk)
            return {"changed": True}
        return {"changed": False}


if __name__ == "__main__":
    AuthentikUserModule(MODULE_ARGS, False, REQUIRED_IF).run()
