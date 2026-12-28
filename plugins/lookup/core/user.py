#!/usr/bin/python


DOCUMENTATION = """
name: user
author:
    - Charon De Beukelaer (@charondb)
short_description: Lookup users from Authentik
description:
    - Returns a list of users from Authentik matching the given query parameters.
    - Wraps the GET /api/v3/core/users/ endpoint.
version_added: "0.1.0"
requirements:
    - authentik_client
notes:
  - An unmatched query returns an empty list. Missing or ambiguous group references raise an error.
  - API errors report the lookup and available HTTP status without response bodies.
options:
    _terms:
        description: One optional username, equivalent to O(username).
    server_url:
        description: Authentik server URL.
        type: str
        required: true
        env:
            - name: AUTHENTIK_SERVER_URL
        vars:
            - name: authentik_server_url
    api_token:
        description: API token for authenticating with Authentik.
        type: str
        required: true
        env:
            - name: AUTHENTIK_API_TOKEN
        vars:
            - name: authentik_api_token
    verify_ssl:
        description: Verify the server TLS certificate.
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
    all_pages:
        description: Fetch all matching pages unless O(page) is set.
        type: bool
        default: false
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
        description: Filter by username. Cannot be combined with a positional username.
        type: str
        required: false
    uuid:
        description: Filter by UUID.
        type: str
        required: false
"""

EXAMPLES = """
- name: Get a user by positional username
  ansible.builtin.set_fact:
    accounts: "{{ lookup('charondb.authentik.core.user', 'jdoe') }}"
  no_log: true

- name: List active internal users across all pages
  ansible.builtin.set_fact:
    active_users: >-
      {{ lookup('charondb.authentik.core.user', is_active=true,
                type=['internal'], all_pages=true, page_size=50) }}
  no_log: true

- name: Read the first page of group members
  ansible.builtin.set_fact:
    members: "{{ lookup('charondb.authentik.core.user', groups=['authentik Admins'], page=1) }}"
  no_log: true
"""

RETURN = """
_list:
    description: List of user objects including read-only identifiers. Returns one page by default.
    type: list
    elements: dict
"""

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_group_utils import (
        GroupReferenceError,
        resolve_group_references,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikModelLookupModule,
        LookupValidationError,
    )
except ImportError:
    from plugins.module_utils.authentik_group_utils import (
        GroupReferenceError,
        resolve_group_references,
    )
    from plugins.module_utils.authentik_lookup_module import (
        AuthentikModelLookupModule,
        LookupValidationError,
    )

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
    "uuid",
]


class AuthentikUserLookupModule(AuthentikModelLookupModule):
    lookup_name = "User"

    def exec_lookup(self, terms):
        username = self.get_selector(terms, "username")
        query_kwargs = self.get_query_params(_QUERY_PARAMS)
        if username is not None:
            query_kwargs["username"] = username

        groups = self.get_option("groups")
        if groups:
            try:
                resolved = resolve_group_references(self.client.core, groups)
            except GroupReferenceError:
                raise LookupValidationError(
                    "Group name is missing or ambiguous. Check the name or use a group UUID."
                ) from None
            query_kwargs["groups_by_pk"] = query_kwargs.get("groups_by_pk", []) + resolved

        return self.fetch_pages(self.client.core.core_users_list, **query_kwargs)


## We want a reference to the lookup module class for Ansible
class LookupModule(AuthentikUserLookupModule):
    pass
