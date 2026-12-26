DOCUMENTATION = """
name: group
author:
    - Charon De Beukelaer (@charondb)
short_description: Lookup groups from Authentik
description:
    - Returns a list of groups from Authentik matching the given query parameters.
    - Wraps the GET /api/v3/core/groups/ endpoint.
version_added: "0.1.1"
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
    group_uuid:
        description: Retrieve one group by UUID. Only inclusion options can accompany this selector.
        type: str
    include_children:
        description: Include child groups.
        type: bool
    include_inherited_roles:
        description: Include inherited roles.
        type: bool
    include_parents:
        description: Include parent groups.
        type: bool
    include_users:
        description: Include users in each group.
        type: bool
    is_superuser:
        description: Filter by superuser status.
        type: bool
    members_by_pk:
        description: Filter by user IDs.
        type: list
        elements: int
    members_by_username:
        description: Filter by usernames.
        type: list
        elements: str
    name:
        description: Filter by group name.
        type: str
    ordering:
        description: Field to order groups by.
        type: str
    search:
        description: Search term for groups.
        type: str
    page:
        description: Return a single page by number, starting at 1.
        type: int
    page_size:
        description: Number of groups requested per page.
        type: int
    all_pages:
        description: Fetch all matching groups unless O(page) or O(group_uuid) is set.
        type: bool
        default: true
"""

EXAMPLES = """
- name: Get all groups without their users
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.group',
           server_url=authentik_url, api_token=authentik_token,
           page_size=100, include_users=false) }}

- name: Get the second page of groups ordered by name
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.group',
           server_url=authentik_url, api_token=authentik_token,
           ordering='name', page=2, page_size=10) }}
"""

RETURN = """
_list:
    description: List of group objects returned by Authentik.
    type: list
    elements: dict
"""

from ansible.errors import AnsibleError

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikLookupModule,
    )
except ImportError:
    from plugins.module_utils.authentik_lookup_module import AuthentikLookupModule

_RETRIEVE_PARAMS = [
    "include_children",
    "include_inherited_roles",
    "include_parents",
    "include_users",
]
_LIST_PARAMS = [
    "is_superuser",
    "members_by_pk",
    "members_by_username",
    "name",
    "ordering",
    "page",
    "page_size",
    "search",
]


class AuthentikGroupLookupModule(AuthentikLookupModule):
    def exec_lookup(self, terms):
        group_uuid = self.get_option("group_uuid")
        options = self.get_query_params(_RETRIEVE_PARAMS)
        filters = self.get_query_params(_LIST_PARAMS)

        if group_uuid:
            if filters:
                raise AnsibleError("group_uuid cannot be combined with list filters or pagination.")
            return [self.client.core.core_groups_retrieve(group_uuid=group_uuid, **options)]

        return self.fetch_pages(self.client.core.core_groups_list, **options, **filters)


class LookupModule(AuthentikGroupLookupModule):
    pass
