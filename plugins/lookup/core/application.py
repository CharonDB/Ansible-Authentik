DOCUMENTATION = """
name: application
author:
- Charon De Beukelaer (@charondb)
short_description: Look up Authentik applications
description:
- Retrieve one application by slug or list applications matching the supplied filters.
requirements:
- authentik_client
notes:
  - An unmatched list returns an empty list. A missing application slug raises an HTTP 404 lookup error.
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
    description: One optional application slug.
  slug:
    description: Retrieve one application by slug without list filters.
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
    description: Fetch all matching applications unless a page or slug is specified.
    type: bool
    default: true
  name:
    description: Match an exact application name within the fetched pages. Use O(search) for partial matches.
    type: str
  group:
    description: Filter by application group.
    type: str
  for_user:
    description: Limit results to a user ID.
    type: int
  only_with_launch_url:
    description: Filter by availability of a launch URL.
    type: bool
  superuser_full_list:
    description: Request the complete list for a superuser.
    type: bool
  meta_description:
    description: Filter by description.
    type: str
  meta_launch_url:
    description: Filter by launch URL.
    type: str
  meta_publisher:
    description: Filter by publisher.
    type: str
"""

EXAMPLES = """
- name: Look up Authentik applications
  ansible.builtin.set_fact:
    authentik_application: "{{ lookup('charondb.authentik.core.application', slug='portal') }}"
  no_log: true
"""

RETURN = """
_raw:
  description: List of matching objects.
  type: list
  elements: dict
"""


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

FILTERS = (
    "ordering",
    "search",
    "page",
    "page_size",
    "name",
    "group",
    "for_user",
    "only_with_launch_url",
    "superuser_full_list",
    "meta_description",
    "meta_launch_url",
    "meta_publisher",
)


class LookupModule(AuthentikModelLookupModule):
    lookup_name = "Application"

    def exec_lookup(self, terms):
        slug = self.get_selector(terms, "slug")
        filters = self.get_query_params(FILTERS)
        if slug is not None:
            if filters:
                raise LookupValidationError(
                    "slug cannot be combined with list filters or pagination."
                )
            return [self.client.core.core_applications_retrieve(slug=slug)]
        response = self.fetch_pages(self.client.core.core_applications_list, **filters)
        if "name" not in filters:
            return response
        # Some servers include unrelated applications even with a name filter.
        return [app for app in self.extract_results(response) if app.name == filters["name"]]
