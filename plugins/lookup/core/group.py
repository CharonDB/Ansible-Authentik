DOCUMENTATION = """
name: users
author:
    - Charon De Beukelaer (@charondb)
short_description: Lookup users from Authentik
description:
    - Returns a list of users from Authentik matching the given query parameters.
    - Wraps the GET /api/v3/core/users/ endpoint.
version_added: "0.1.1"
requirements:
    - authentik_client
options:
    
"""

EXAMPLES = """
- name: Get all groups
  ansible.builtin.debug:
    msg: "{{ lookup('charondb.authentik.core.group', server_url=authentik_url, api_token=authentik_token) }}"

- name: Get active internal groups
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.group',
           server_url=authentik_url,
           api_token=authentik_token,
           is_active=true,
           type=['internal']) }}

- name: Search for a group by name
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.group',
           server_url=authentik_url,
           api_token=authentik_token,
           name='authentik Admins') }}

- name: Get groups by name or UUID
  ansible.builtin.debug:
    msg: >-
      {{ lookup('charondb.authentik.core.group',
           server_url=authentik_url,
           api_token=authentik_token,
           name='authentik Admins') }}
"""

RETURN = """
_list:
    description: List of group objects returned by Authentik.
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
    "include_children",
    "include_inherited_roles",
    "include_parents",
    "include_users",
    "is_superuser",
    "members_by_pk",
    "members_by_username",
    "name",
    "ordering",
    "search",
]

class AuthentikGroupLookupModule(AuthentikLookupModule):
    def exec_lookup(self, terms):
        return self.client.core.core_groups_list(
            **self.get_query_params(_QUERY_PARAMS)
        )