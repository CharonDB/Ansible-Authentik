DOCUMENTATION = """
name: file
author:
- Charon De Beukelaer (@charondb)
short_description: Look up Authentik files
description:
- Return file metadata without downloading file contents.
requirements:
- authentik_client
notes:
  - An unmatched file name or search returns an empty list.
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
    description: One optional exact file name.
  name:
    description: Match an exact file name instead of a search.
    type: str
  usage:
    description: File usage to list.
    type: str
    choices: [media]
    default: media
  search:
    description: Search file names.
    type: str
  manageable_only:
    description: Restrict results to manageable files.
    type: bool
"""

EXAMPLES = """
- name: Look up Authentik files
  ansible.builtin.set_fact:
    authentik_file: "{{ lookup('charondb.authentik.admin.file', usage='media', manageable_only=true) }}"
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


class LookupModule(AuthentikModelLookupModule):
    lookup_name = "File"

    def exec_lookup(self, terms):
        name = self.get_selector(terms, "name")
        filters = self.get_query_params(("usage", "search", "manageable_only"))
        if "usage" in filters:
            from authentik_client import UsageEnum

            try:
                filters["usage"] = UsageEnum(filters["usage"])
            except ValueError:
                raise LookupValidationError("File usage must be media.") from None
        if name is None:
            return self.client.admin.admin_file_list(**filters)
        if "search" in filters:
            raise LookupValidationError("name cannot be combined with search.")
        files = self.client.admin.admin_file_list(search=name.lower(), **filters)
        return [file for file in files if file.name == name]
