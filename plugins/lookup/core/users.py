#!/usr/bin/python


DOCUMENTATION = """
name: users
author:
    - Charon De Beukelaer (@charondb)
short_description: Lookup users from Authentik
description:
    - Returns a list of users from Authentik matching the given query parameters.
    - Wraps the GET /api/v3/core/users/ endpoint.
version_added: "2024.12.3"
requirements:
    - authentik_client
options:
    server_url:
        description: URL of the Authentik instance.
        type: str
        required: true
        vars:
            - name: authentik_server_url
    api_token:
        description: API token for authenticating with Authentik.
        type: str
        required: false
        vars:
            - name: authentik_api_token
    verify_ssl:
        description: Whether to verify SSL certificates.
        type: bool
        default: true
        vars:
            - name: authentik_verify_ssl
    attributes:
        description: Filter by attributes (JSON string).
        type: str
        required: false
    email:
        description: Filter by email address.
        type: str
        required: false
    groups:
        description:
            - Filter by group names or UUIDs. Names must resolve to exactly one group.
            - Resolved groups are added to O(groups_by_pk); O(groups_by_name) remains a separate filter.
            - A group name that is a valid UUID is treated as a UUID.
        type: list
        elements: str
        required: false
    groups_by_name:
        description: Filter by group names.
        type: list
        elements: str
        required: false
    groups_by_pk:
        description: Filter by group UUIDs.
        type: list
        elements: str
        required: false
    include_groups:
        description: Include group membership in results.
        type: bool
        default: true
    include_roles:
        description: Include role membership in results.
        type: bool
        default: true
    is_active:
        description: Filter by active status.
        type: bool
        required: false
    is_superuser:
        description: Filter by superuser status.
        type: bool
        required: false
    name:
        description: Filter by display name.
        type: str
        required: false
    ordering:
        description: Field to use for ordering results.
        type: str
        required: false
    page:
        description: Page number for paginated results.
        type: int
        required: false
    page_size:
        description: Number of results per page.
        type: int
        required: false
    path:
        description: Filter by path.
        type: str
        required: false
    path_startswith:
        description: Filter by path prefix.
        type: str
        required: false
    roles_by_name:
        description: Filter by role names.
        type: list
        elements: str
        required: false
    roles_by_pk:
        description: Filter by role UUIDs.
        type: list
        elements: str
        required: false
    search:
        description: Search term applied across multiple fields.
        type: str
        required: false
    type:
        description: Filter by user type.
        type: list
        elements: str
        required: false
    username:
        description: Filter by username.
        type: str
        required: false
    uuid:
        description: Filter by UUID.
        type: str
        required: false
"""

EXAMPLES = """
- name: Get all users
  ansible.builtin.debug:
    msg: "{{ lookup('charondb.authentik.core.users', server_url=authentik_url, api_token=authentik_token) }}"

- name: Get active internal users
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.users',
           server_url=authentik_url,
           api_token=authentik_token,
           is_active=true,
           type=['internal']) }}

- name: Search for a user by username
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.users',
           server_url=authentik_url,
           api_token=authentik_token,
           username='jdoe') }}

- name: Get users in a group by name or UUID
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.users',
           server_url=authentik_url,
           api_token=authentik_token,
           groups=['authentik Admins']) }}
"""

RETURN = """
_list:
    description: List of user objects returned by Authentik.
    type: list
    elements: dict
"""

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_group_utils import (
        resolve_group_references,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikLookupModule,
    )
except ImportError:
    from plugins.module_utils.authentik_group_utils import (
        resolve_group_references,
    )
    from plugins.module_utils.authentik_lookup_module import AuthentikLookupModule

_QUERY_PARAMS = [
    "attributes",
    "email",
    "groups_by_name",
    "groups_by_pk",
    "include_groups",
    "include_roles",
    "is_active",
    "is_superuser",
    "name",
    "ordering",
    "page",
    "page_size",
    "path",
    "path_startswith",
    "roles_by_name",
    "roles_by_pk",
    "search",
    "type",
    "username",
    "uuid",
]


class AuthentikUsersLookupModule(AuthentikLookupModule):
    def exec_lookup(self, terms):
        query_kwargs = {}
        for param in _QUERY_PARAMS:
            value = self.get_option(param)
            if value is not None:
                if param in ("groups_by_name", "groups_by_pk"):
                    value = [str(item) for item in value]
                query_kwargs[param] = value

        groups = self.get_option("groups")
        if groups:
            resolved = resolve_group_references(self.client.core, groups)
            query_kwargs["groups_by_pk"] = list(query_kwargs.get("groups_by_pk") or []) + resolved
        return self.client.core.core_users_list(**query_kwargs)


## We want a reference to the lookup module class for Ansible
class LookupModule(AuthentikUsersLookupModule):
    pass
