#!/usr/bin/python
# See settings.yml for full module documentation

import json

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule

try:
    from authentik_client import ApiException, PatchedSettingsRequest
except ImportError:
    ApiException = None
    PatchedSettingsRequest = None


MODULE_ARGS = {
    "avatars": {"type": "str"},
    "default_user_change_name": {"type": "bool"},
    "default_user_change_email": {"type": "bool"},
    "default_user_change_username": {"type": "bool"},
    "event_retention": {"type": "str"},
    "reputation_lower_limit": {"type": "int"},
    "reputation_upper_limit": {"type": "int"},
    "footer_links": {"type": "list", "elements": "dict"},
    "gdpr_compliance": {"type": "bool"},
    "impersonation": {"type": "bool"},
    "impersonation_require_reason": {"type": "bool"},
    "default_token_duration": {"type": "str"},
    "default_token_length": {"type": "int"},
    "pagination_default_page_size": {"type": "int"},
    "pagination_max_page_size": {"type": "int"},
    "flags": {
        "type": "dict",
        "options": {
            "enterprise_audit_include_expanded_diff": {"type": "bool"},
            "policies_buffered_access_view": {"type": "bool"},
            "flows_continuous_login": {"type": "bool"},
            "flows_refresh_others": {"type": "bool"},
        },
    },
}


class AuthentikSettingsModule(AuthentikBaseModule):
    RESOURCE_NAME = "settings"

    def __init__(self):
        super().__init__(argument_spec=MODULE_ARGS, supports_check_mode=True)

    def exec_module(self, **kwargs):
        return self.ensure_present(self.get_resource())

    def get_resource(self):
        return self.request_settings("GET")

    def diff(self, current):
        changes = super().diff(current)
        if "flags" in changes:
            # PATCH replaces the flags object.
            current_flags = current["flags"]
            flags = current_flags | {
                key: value for key, value in changes.pop("flags").items() if value is not None
            }
            if flags != current_flags:
                changes["flags"] = flags
        return changes

    def desired_state(self):
        return {key: self.params[key] for key in MODULE_ARGS}

    def update_resource(self, current, changes):
        flags = changes.pop("flags", None)
        body = PatchedSettingsRequest(**changes).to_dict()
        if flags is not None:
            body["flags"] = flags
        return self.request_settings("PATCH", body)

    def request_settings(self, method, body=None):
        # Authentik can return and accept sparse flags. The generated settings
        # methods require every flag key both when reading and when writing.
        api_client = self.client.api_client
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = api_client.param_serialize(
            method=method,
            resource_path="/admin/settings/",
            header_params=headers,
            body=body,
            auth_settings=["authentik"],
        )
        response = api_client.call_api(*request)
        data = response.read()
        if not 200 <= response.status < 300:
            raise ApiException.from_response(
                http_resp=response, body=data.decode("utf-8"), data=None
            )
        return json.loads(data)


def main():
    AuthentikSettingsModule()


if __name__ == "__main__":
    main()
