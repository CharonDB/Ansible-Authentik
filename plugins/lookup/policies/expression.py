DOCUMENTATION = """
name: expression
author:
- Charon De Beukelaer (@charondb)
short_description: Look up Authentik expression policies
description:
- Retrieve one expression policy by UUID or list expression policies matching filters.
requirements:
- authentik_client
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
    description: One optional expression policy UUID.
  policy_uuid:
    description: Retrieve one expression policy by UUID.
    type: str
  name:
    description: Filter by policy name.
    type: str
  expression:
    description: Filter by expression content.
    type: str
  execution_logging:
    description: Filter by execution logging status.
    type: bool
  search:
    description: Search term for expression policies.
    type: str
  ordering:
    description: Field used to order expression policies.
    type: str
  page:
    description: Return a single page by number, starting at 1.
    type: int
  page_size:
    description: Number of policies requested per page.
    type: int
  all_pages:
    description: Fetch all matching policies unless page or policy_uuid is set.
    type: bool
    default: true
"""

EXAMPLES = """
- name: Look up expression policies
  ansible.builtin.set_fact:
    engineering_policies: "{{ lookup('charondb.authentik.policies.expression', name='Engineering access') }}"
"""

RETURN = """
_raw:
  description: List of matching expression policy objects.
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


_LIST_PARAMS = [
    "execution_logging",
    "expression",
    "name",
    "ordering",
    "page",
    "page_size",
    "search",
]


class LookupModule(AuthentikModelLookupModule):
    lookup_name = "Expression policy"

    def exec_lookup(self, terms):
        policy_uuid = self.get_selector(terms, "policy_uuid")
        filters = self.get_query_params(_LIST_PARAMS)

        if policy_uuid is not None:
            try:
                policy_uuid = UUID(policy_uuid)
            except ValueError:
                raise LookupValidationError("Provide a valid expression policy UUID.") from None
            if filters:
                raise LookupValidationError(
                    "policy_uuid cannot be combined with list filters or pagination."
                )
            return [
                self.client.policies.policies_expression_retrieve(
                    policy_uuid=policy_uuid
                )
            ]

        return self.fetch_pages(
            self.client.policies.policies_expression_list,
            **filters,
        )
