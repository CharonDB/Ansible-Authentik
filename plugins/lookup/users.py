#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = """
name: users
author:
    - Charon De Beukelaer (@charondb)
short_description: Lookup users from Authentik
description:
    - Returns a list of users from Authentik matching the given query parameters.
    - Wraps the GET /api/v3/core/users/ endpoint.
version_added: "2024.12.3"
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
    attributes:
        description: Filter by attributes (JSON string).
        type: str
        required: false
    email:
        description: Filter by email address.
        type: str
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
        description: Filter by username.
        type: str
        required: false
    uuid:
        description: Filter by UUID.
        type: str
        required: false
"""

EXAMPLES = """
- name: Get all users
  ansible.builtin.debug:
    msg: "{{ lookup('authentik.authentik.users', server_url=authentik_url, api_token=authentik_token) }}"

- name: Get active internal users
  ansible.builtin.debug:
    msg: >-
      {{ lookup('authentik.authentik.users',
           server_url=authentik_url,
           api_token=authentik_token,
           is_active=true,
           type=['internal']) }}

- name: Search for a user by username
  ansible.builtin.debug:
    msg: >-
      {{ lookup('authentik.authentik.users',
           server_url=authentik_url,
           api_token=authentik_token,
           username='jdoe') }}
"""

RETURN = """
_list:
    description: List of user objects returned by Authentik.
    type: list
    elements: dict
"""

import json

from ansible.errors import AnsibleError
from ansible.plugins.lookup import LookupBase
from ansible.utils.display import Display

try:
    import authentik_client

    HAS_AUTHENTIK_CLIENT = True
except ImportError:
    HAS_AUTHENTIK_CLIENT = False

display = Display()

# Query parameters accepted by core_users_list and their types.
# None means pass as-is; entries with a type hint are cast before passing.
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
    "username",
    "uuid",
]


class LookupModule(LookupBase):

    def run(self, terms, variables=None, **kwargs):
        if not HAS_AUTHENTIK_CLIENT:
            raise AnsibleError("The 'authentik_client' library is required for this lookup plugin.")

        self.set_options(var_options=variables, direct=kwargs)

        server_url = self.get_option("server_url")
        api_token = self.get_option("api_token")
        verify_ssl = self.get_option("verify_ssl")

        if not server_url:
            raise AnsibleError("'server_url' is required for the authentik users lookup.")
        if not api_token:
            raise AnsibleError("'api_token' is required for the authentik users lookup.")

        config = authentik_client.Configuration(
            host=server_url,
            access_token=api_token,
        )
        config.verify_ssl = verify_ssl

        query_kwargs = {}
        for param in _QUERY_PARAMS:
            value = self.get_option(param)
            if value is not None:
                query_kwargs[param] = value

        try:
            with authentik_client.ApiClient(config) as api_client:
                core_api = authentik_client.CoreApi(api_client)
                response = core_api.core_users_list(**query_kwargs)
        except authentik_client.ApiException as e:
            raise AnsibleError("Authentik API error: {}".format(e))
        except Exception as e:
            raise AnsibleError("Failed to query Authentik users: {}".format(e))

        if response is None:
            return [[]]

        if hasattr(response, "results") and response.results is not None:
            results = list(response.results)
        elif isinstance(response, list):
            results = response
        else:
            results = []

        users = [json.loads(json.dumps(u.to_dict(), default=str)) for u in results]
        return [users]
