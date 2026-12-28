try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module import (
        AuthentikLookupModule,
        LookupValidationError,
    )
except ImportError:
    from plugins.module_utils.authentik_lookup_module import (
        AuthentikLookupModule,
        LookupValidationError,
    )

DOCUMENTATION = """
name: oauth2_secret
short_description: Retrieve one OAuth2 provider's client secret
description:
  - Look up one OAuth2 provider by exact name and return its client secret.
  - Use C(no_log=true) on every task that handles the value. Disable diffs for templates.
  - This read-only lookup also runs in check mode. It fails if the secret is unavailable.
author:
  - Charon De Beukelaer (@charondb)
options:
  _terms:
    description: One exact OAuth2 provider name.
    required: true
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
"""

EXAMPLES = """
- name: Configure an application with its existing provider secret
  ansible.builtin.template:
    src: portal.ini.j2
    dest: /etc/portal.ini
    mode: '0600'
  vars:
    portal_secret: "{{ lookup('charondb.authentik.providers.oauth2_secret', 'Portal') }}"
  no_log: true
  diff: false
"""

RETURN = """
_raw:
  description: Client secret for the requested provider.
  type: str
"""


class LookupModule(AuthentikLookupModule):
    lookup_name = "OAuth2 client secret"

    def exec_lookup(self, terms):
        if len(terms) != 1 or not isinstance(terms[0], str) or not terms[0].strip():
            raise LookupValidationError("Specify exactly one non-empty OAuth2 provider name.")
        name = terms[0]
        try:
            response = self.client.providers.providers_oauth2_list(name=name)
        except Exception:
            # Raw SDK errors can contain provider data.
            raise LookupValidationError("Unable to retrieve the OAuth2 provider.") from None

        if not response.results or response.results[0].name != name:
            raise LookupValidationError("No matching OAuth2 provider found.")
        if len(response.results) != 1 or response.pagination.count != 1:
            raise LookupValidationError("Multiple OAuth2 providers matched the name.")
        return response

    @staticmethod
    def serialize_results(results):
        # The base lookup wraps this scalar in Ansible's required result list.
        secret = results[0].client_secret
        if not secret:
            raise LookupValidationError("The OAuth2 provider has no available client secret.")
        return secret
