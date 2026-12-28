DOCUMENTATION = """
name: settings
author:
- Charon De Beukelaer (@charondb)
short_description: Read Authentik tenant settings
description:
- Read current tenant settings without adding defaults for missing flags.
requirements:
- authentik_client
notes:
  - A denied request or a response that is not a settings object raises a lookup error.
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
"""

EXAMPLES = """
- name: Read Authentik tenant settings
  ansible.builtin.set_fact:
    authentik_settings: "{{ lookup('charondb.authentik.admin.settings') }}"
  no_log: true
"""

RETURN = """
_raw:
  description: A list containing the tenant settings dictionary.
  type: list
  elements: dict
"""

import json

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


class LookupModule(AuthentikLookupModule):
    lookup_name = "Tenant settings"

    def exec_lookup(self, terms):
        if terms:
            raise LookupValidationError("The settings lookup takes no terms.")
        # The generated Settings model requires every flag, even for sparse responses.
        response = self.client.admin.admin_settings_retrieve_without_preload_content()
        with response:
            if response.status != 200:
                raise LookupValidationError(self._api_error_message(response.status))
            settings = json.loads(response.read())
        if not isinstance(settings, dict):
            raise LookupValidationError("Expected a tenant settings object.")
        return [settings]
