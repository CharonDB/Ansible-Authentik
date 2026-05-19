#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

import authentik_client
import datetime
import json

try:
    from ansible_collections.authentik.authentik.plugins.module_utils.base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.base_module import AuthentikBaseModule

__metaclass__ = type

DOCUMENTATION = """
---
module: token
short_description: Manage token objects in Authentik
description:
    - Create, update and delete token objects in Authentik.
version_added: "2024.12.3"
author:
    - Charon De Beukelaer (@charondb)
requirements:
    - authentik_client
notes:
    - Check mode is supported.
    - This module requires access to an Authentik instance with appropriate API permissions.
    - Uses the /core/tokens API endpoints to manage token objects.
extends_documentation_fragment:
    - authentik.authentik.base.PROVIDER
options:

"""

MODULE_ARGS = dict(
    identifier=dict(type="str", required=True),
    intent=dict(type="str", choices=["verification", "api", "recovery", "app_password"]),
    key=dict(type="str", required=False, no_log=True),
    user=dict(type="int", required=False),
    description=dict(type="str", required=False),
    expires_at=dict(type="str", required=False, default=None),
    expires=dict(type="bool", required=False, default=False),
    state=dict(type="str", choices=["present", "absent"], default="present"),
)
REQUIRED_IF = [("state", "present", ["identifier"])]
MODEL = "token"


class AuthentikTokenModule(AuthentikBaseModule):

    def ensure_present(self): 
        params: dict = self.module.params

        response = self.manager.core().core_tokens_list(
            identifier=self.module.params["identifier"]
        )
        if response is None:
            candidates = []
        elif isinstance(response, list):
            candidates = response
        elif hasattr(response, "results") and response.results is not None:
            candidates = list(response.results)
        else:
            candidates = []

        token = None
        for t in candidates:
            if getattr(t, "identifier", None) == self.module.params["identifier"]:
                token = t
                break

        if token is not None:
            # Token already exists, check if update is needed
            changed = False
            # We only want to check the fields that can be updated
            for field in ["intent", "user", "description"]:
                if (
                    self.module.params[field] is not None
                    and getattr(token, field) != self.module.params[field]
                ):
                    changed = True
                if expires_bool := getattr(token, "expiring", None):
                  if expires_bool != params.get("expires"):
                      changed = True
                  if expiration_date := getattr(token, "expires_at", None):
                      if expiration_date != params.get("expires_at"):
                          changed = True
            if changed:
                request = authentik_client.TokenRequest(
                    intent=self.module.params["intent"],
                    user=self.module.params["user"],
                    description=self.module.params["description"],
                    expires=params.get("expires_at"),
                    expiring=params.get("expires"),
                )
                self.manager.core().core_tokens_update(token.slug, request)
            token_data = json.loads(json.dumps(token.to_dict(), default=str))
            return {"changed": changed, "token": token_data}
        else:
            # Token does not exist, create it
            request = authentik_client.TokenRequest(
                identifier=self.module.params["identifier"],
                intent=self.module.params["intent"],
                user=self.module.params["user"],
                description=self.module.params["description"],
                expires=params.get("expires_at"),
                expiring=params.get("expires"),
            )
            token = self.manager.core().core_tokens_create(request)
            token_data = json.loads(json.dumps(token.to_dict(), default=str))
            if key := params.get("key"):
                self.manager.core().core_tokens_set_key_create(token.identifier, key)

            return {"changed": True, "token": token_data}

    def ensure_absent(self):
        response = self.manager.core().core_tokens_list(
            identifier=self.module.params["identifier"]
        )
        if response is None:
            candidates = []
        elif isinstance(response, list):
            candidates = response
        elif hasattr(response, "results") and response.results is not None:
            candidates = list(response.results)
        else:
            candidates = []

        token = None
        for t in candidates:
            if getattr(t, "identifier", None) == self.module.params["identifier"]:
                token = t
                break

        if token is not None:
            self.manager.core().core_tokens_destroy(token.slug)
            return {"changed": True}
        return {"changed": False}


if __name__ == "__main__":
    AuthentikTokenModule(MODULE_ARGS, False, REQUIRED_IF).run()
