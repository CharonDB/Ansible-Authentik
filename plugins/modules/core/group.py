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
    from authentik_client import GroupRequest, PatchedGroupRequest
except ImportError:
    # AuthentikBaseModule.__init__ already fails the module cleanly if the
    # authentik_client library is missing, before create_resource/update_resource
    # ever run - this just keeps the module importable for documentation tooling.
    GroupRequest = None
    PatchedGroupRequest = None

__metaclass__ = type

DOCUMENTATION = """
---
module: group
short_description: Manage groups in Authentik
description:
    - Create, update and delete groups in Authentik.
version_added: "2026.2.3"
author:
    - Charon De Beukelaer (@charondb)
requirements:
    - authentik_client
notes:
    - Check mode is supported.
    - This module requires access to an Authentik instance with appropriate API permissions.
    - Uses the /core/groups API endpoints to manage group objects.
extends_documentation_fragment:
    - charondb.authentik.base.PROVIDER
options:
    name:
        description: The unique name for the group.
        type: str
        required: true
    is_superuser:
        description: Whether members of this group should be treated as superusers.
        type: bool
        default: false
    parents:
        description: List of parent groups - each entry can be an exact group name or the group's UUID.
        type: list
        elements: str
        required: false
    users:
        description: List of user IDs (integer primary keys, not usernames) that should be members of this group.
        type: list
        elements: int
        required: false
    attributes:
        description: Custom attributes for the group.
        type: dict
        required: false
    roles:
        description: List of role UUIDs assigned to this group.
        type: list
        elements: str
        required: false
    state:
        description: Whether the group should exist or not.
        type: str
        choices: [present, absent]
        default: present
"""

EXAMPLES = """
- name: Ensure a group is present
  charondb.authentik.core.group:
    name: engineering
    is_superuser: false
    state: present

- name: Ensure a group is absent
  charondb.authentik.core.group:
    name: engineering
    state: absent
"""

RETURN = """
group:
    description: The group object, as returned by the Authentik API.
    type: dict
    returned: when state is present
changed:
    description: Whether any change was made.
    type: bool
    returned: always
"""

MODULE_ARGS = dict(
    name=dict(type="str", required=True),
    is_superuser=dict(type="bool", required=False, default=False),
    parents=dict(type="list", elements="str", required=False),
    users=dict(type="list", elements="int", required=False),
    attributes=dict(type="dict", required=False),
    roles=dict(type="list", elements="str", required=False),
    state=dict(type="str", choices=["present", "absent"], default="present"),
)


class AuthentikGroupModule(AuthentikCoreDomainModule):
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
            self.fail(
                f"Multiple groups found with name "
                f"'{self.params['name']}'"
            )

        return response.results[0]

    def create_resource(self):
        request = GroupRequest(
            name=self.params["name"],
            is_superuser=self.params["is_superuser"],
            parents=self.resolve_group_references(self.params["parents"]) or [],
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
        self.client.core.core_groups_destroy(
            group_uuid=current.pk
        )

    def desired_state(self):
        return {
            "name": self.params["name"],
            "is_superuser": self.params["is_superuser"],
            "parents": self.resolve_group_references(self.params["parents"]),
            "users": self.params["users"],
            "attributes": self.params["attributes"],
            "roles": self.params["roles"],
        }


def main():
    AuthentikGroupModule()


if __name__ == "__main__":
    main()
