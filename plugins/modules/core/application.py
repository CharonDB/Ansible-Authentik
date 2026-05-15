#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function

import authentik_client

try:
    from ansible_collections.authentik.authentik.plugins.module_utils.base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.base_module import BaseModule

__metaclass__ = type

DOCUMENTATION = """
---
module: application
short_description: Manage application objects in Authentik
description:
    - Create, update and delete application objects in Authentik.
version_added: "2024.12.3"
author:
    - Charon De Beukelaer (@charondb)
requirements:
    - authentik_client
notes:
    - Check mode is supported.
    - This module requires access to an Authentik instance with appropriate API permissions.
    - Uses the /core/applications API endpoints to manage application objects.
extends_documentation_fragment:
    - authentik.authentik.base.PROVIDER
options:

"""

MODULE_ARGS = dict(
    server_url=dict(type="str", required=True),
    api_token=dict(type="str", required=False, no_log=True),
    api_token_id=dict(type="str", required=False),
    verify_ssl=dict(type="bool", default=True),
    timeout=dict(type="int", default=30),
    name=dict(type="str", required=True),
    slug=dict(type="str", required=True),
    state=dict(type="str", choices=["present", "absent"], default="present"),
)
CHECK_MODE_SUPPORTED = True
REQUIRED_IF = [("state", "present", ["name"])]
MODEL = "application"


class AuthentikApplicationModule(AuthentikBaseModule):

    def ensure_present(self):
        response = self.manager.core().core_applications_list(
            name=self.module.params["name"]
        )
        if response is None:
            candidates = []
        elif isinstance(response, list):
            candidates = response
        elif hasattr(response, "results") and response.results is not None:
            candidates = list(response.results)
        else:
            candidates = []

        application = None
        for app in candidates:
            if getattr(app, "name", None) == self.module.params["name"]:
                application = app
                break

        if application is not None:
            # Application already exists, check if update is needed
            changed = False
            # We only want to check the fields that can be updated
            for field in ["name", "slug"]:
                if (
                    self.module.params[field] is not None
                    and getattr(application, field) != self.module.params[field]
                ):
                    changed = True
            if changed:
                request = authentik_client.ApplicationRequest(
                    name=self.module.params["name"],
                    slug=self.module.params["slug"],
                )
                self.manager.core().core_applications_update(application.slug, request)
            return {"changed": changed, "application": application.to_dict()}
        else:
            # Application does not exist, create it
            request = authentik_client.ApplicationRequest(
                name=self.module.params["name"],
                slug=self.module.params["slug"],
            )
            application = self.manager.core().core_applications_create(request)
            return {"changed": True, "application": application.to_dict()}

    def ensure_absent(self):
        response = self.manager.core().core_applications_list(
            name=self.module.params["name"]
        )
        if response is None:
            candidates = []
        elif isinstance(response, list):
            candidates = response
        elif hasattr(response, "results") and response.results is not None:
            candidates = list(response.results)
        else:
            candidates = []

        application = None
        for app in candidates:
            if getattr(app, "name", None) == self.module.params["name"]:
                application = app
                break

        if application is not None:
            self.manager.core().core_applications_destroy(application.slug)
            return {"changed": True}
        return {"changed": False}


if __name__ == "__main__":
    AuthentikApplicationModule(MODULE_ARGS, CHECK_MODE_SUPPORTED, REQUIRED_IF).run()
