from ansible.errors import AnsibleError

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikLookupModule,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.uuid_utils import (
        ensure_uuid,
        ensure_uuid_list,
    )
except ImportError:
    from plugins.module_utils.authentik_lookup_module import AuthentikLookupModule
    from plugins.module_utils.uuid_utils import ensure_uuid, ensure_uuid_list

DOCUMENTATION = """
name: oauth2
short_description: List OAuth2 providers or retrieve one by ID
description:
  - Returns one API page of provider metadata without client secrets. An ID cannot be combined with list filters.
author:
  - Charon De Beukelaer (@charondb)
options:
  _terms:
    description: One optional exact provider name.
  server_url:
    description: Authentik server URL.
    type: str
    required: true
    env:
      - name: AUTHENTIK_SERVER_URL
    vars:
      - name: authentik_server_url
  api_token:
    description: API token with permission to read the provider.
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
  name:
    description: Exact provider name. Mutually exclusive with a positional name or id.
    type: str
  id:
    description: Provider primary key. Mutually exclusive with name.
    type: int
  access_code_validity:
    description: Access code lifetime.
    type: str
  access_token_validity:
    description: Access token lifetime.
    type: str
  application:
    description: Application UUID.
    type: str
  authorization_flow:
    description: Authorization flow UUID.
    type: str
  client_id:
    description: OAuth2 client identifier.
    type: str
  client_type:
    description: Client type, such as public or confidential.
    type: str
  include_claims_in_id_token:
    description: Filter by whether claims are included in ID tokens.
    type: bool
  issuer_mode:
    description: Issuer mode.
    type: str
  ordering:
    description: API ordering expression.
    type: str
  page:
    description: Page number, starting at one.
    type: int
  page_size:
    description: Number of providers per API page.
    type: int
  property_mappings:
    description: Property mapping UUIDs.
    type: list
    elements: str
  refresh_token_validity:
    description: Refresh token lifetime.
    type: str
  search:
    description: Search text passed to Authentik.
    type: str
  signing_key:
    description: Signing key UUID.
    type: str
  sub_mode:
    description: Subject identifier mode.
    type: str
"""

EXAMPLES = """
- name: List OAuth2 providers or retrieve one by ID
  ansible.builtin.set_fact:
    provider_result: "{{ lookup('charondb.authentik.providers.oauth2', name='Portal') }}"
  no_log: true
"""

RETURN = """
_raw:
  description: Returns one API page of provider metadata without client secrets. An ID cannot be combined with list filters.
  type: list
  elements: dict
"""

FILTERS = (
    "access_code_validity",
    "access_token_validity",
    "application",
    "authorization_flow",
    "client_id",
    "client_type",
    "include_claims_in_id_token",
    "issuer_mode",
    "ordering",
    "page",
    "page_size",
    "property_mappings",
    "refresh_token_validity",
    "search",
    "signing_key",
    "sub_mode",
)


class LookupModule(AuthentikLookupModule):
    def selector(self, terms):
        name = self.get_option("name")
        provider_id = self.get_option("id")
        if terms:
            if len(terms) != 1 or name is not None:
                raise AnsibleError("Specify only one provider name, as a term or with name=.")
            name = terms[0]
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise AnsibleError("Provide a non-empty OAuth2 provider name.")
        if provider_id is not None:
            if name is not None:
                raise AnsibleError("Specify either id or name.")
            if isinstance(provider_id, bool) or not isinstance(provider_id, int) or provider_id < 1:
                raise AnsibleError("Provider id must be a positive integer.")
        return provider_id, name

    def exec_lookup(self, terms):
        provider_id, name = self.selector(terms)
        filters = self.get_query_params(FILTERS)
        if provider_id is not None:
            if filters:
                raise AnsibleError("Provider id cannot be combined with list filters.")
            return [self.client.providers.providers_oauth2_retrieve(id=provider_id)]
        if name is not None:
            filters["name"] = name
        for key in ("application", "authorization_flow", "signing_key", "property_mappings"):
            if key in filters:
                try:
                    filters[key] = (
                        ensure_uuid_list(filters[key])
                        if key == "property_mappings"
                        else ensure_uuid(filters[key])
                    )
                except (TypeError, ValueError, AttributeError):
                    raise AnsibleError(f"Invalid UUID in {key}.") from None
        return self.client.providers.providers_oauth2_list(**filters)

    def _api_error_message(self, exc):
        # SDK validation errors can include the entire provider response.
        status = getattr(exc, "status", None)
        suffix = f" (HTTP {status})" if isinstance(status, int) else ""
        return f"OAuth2 provider lookup failed{suffix}"

    @staticmethod
    def serialize_results(results):
        # The SDK's to_dict() drops read-only fields such as the provider ID.
        return [provider.model_dump(mode="json", exclude={"client_secret"}) for provider in results]
