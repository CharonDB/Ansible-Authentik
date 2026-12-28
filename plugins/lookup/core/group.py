DOCUMENTATION = """
name: group
author:
- Charon De Beukelaer (@charondb)
short_description: Look up Authentik groups
description:
- Retrieve one group by UUID or list groups matching the supplied filters.
requirements:
- authentik_client
notes:
  - An unmatched list returns an empty list. A missing group UUID raises an HTTP 404 lookup error.
  - API errors report the lookup and available HTTP status without response bodies.
options:
  server_url:
    description: Authentik server URL.
    type: str
    required: true
    env:
    - name: AUTHENTIK_SERVER_URL
    vars:
    - name: authentik_server_url
  api_token:
    description: API token with read access to the requested resource.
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
  _terms:
    description: One optional group UUID.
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
  attributes:
    description: Filter by attributes encoded as JSON.
    type: str
"""

EXAMPLES = """
- name: Look up Authentik groups
  ansible.builtin.set_fact:
    authentik_group: "{{ lookup('charondb.authentik.core.group', name='Engineering', include_users=false) }}"
  no_log: true
"""

RETURN = """
_raw:
  description: List of matching objects.
  type: list
  elements: dict
"""

from uuid import UUID

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikModelLookupModule,
        LookupValidationError,
    )
except ImportError:
    from plugins.module_utils.authentik_lookup_module import (
        AuthentikModelLookupModule,
        LookupValidationError,
    )

_RETRIEVE_PARAMS = [
    "include_children",
    "include_inherited_roles",
    "include_parents",
    "include_users",
]
_LIST_PARAMS = [
    "attributes",
    "is_superuser",
    "members_by_pk",
    "members_by_username",
    "name",
    "ordering",
    "page",
    "page_size",
    "search",
]


class LookupModule(AuthentikModelLookupModule):
    lookup_name = "Group"

    def exec_lookup(self, terms):
        group_uuid = self.get_selector(terms, "group_uuid")
        options = self.get_query_params(_RETRIEVE_PARAMS)
        filters = self.get_query_params(_LIST_PARAMS)

        if group_uuid is not None:
            try:
                group_uuid = UUID(group_uuid)
            except ValueError:
                raise LookupValidationError("Provide a valid group UUID.") from None
            if filters:
                raise LookupValidationError(
                    "group_uuid cannot be combined with list filters or pagination."
                )
            return [self.client.core.core_groups_retrieve(group_uuid=group_uuid, **options)]

        return self.fetch_pages(self.client.core.core_groups_list, **options, **filters)
