from __future__ import annotations

import contextlib
import datetime
import uuid

from ansible.module_utils.basic import (
    AnsibleModule,
    env_fallback,
    missing_required_lib,
)

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_client import (
        AUTHENTIK_CLIENT_IMPORT_ERROR,
        HAS_AUTHENTIK_CLIENT,
        AuthentikClient,
        AuthentikClientError,
    )
except ImportError:
    from plugins.module_utils.authentik_client import (
        AUTHENTIK_CLIENT_IMPORT_ERROR,
        HAS_AUTHENTIK_CLIENT,
        AuthentikClient,
        AuthentikClientError,
    )

try:
    from authentik_client.rest import ApiException
except ImportError:
    ApiException = None

AUTHENTIK_COMMON_ARGS = {
    "server_url": {
        "type": "str",
        "required": True,
        "fallback": (env_fallback, ["AUTHENTIK_SERVER_URL"]),
    },
    "api_token": {
        "type": "str",
        "required": False,
        "no_log": True,
        "fallback": (env_fallback, ["AUTHENTIK_API_TOKEN"]),
    },
    "verify_ssl": {"type": "bool", "default": True},
}


def _json_safe(value):
    """Recursively convert types authentik_client's generated to_dict()
    leaves as non-JSON-native (uuid.UUID, datetime) into plain str, so module
    results are always safe to hand to exit_json()."""
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    return value


class AuthentikBaseModule:
    RESOURCE_NAME = None

    def __init__(
        self,
        argument_spec=None,
        supports_check_mode=False,
        mutually_exclusive=None,
        required_together=None,
        required_one_of=None,
        required_if=None,
    ):
        ## Set default specs
        self.argument_spec = dict(AUTHENTIK_COMMON_ARGS)
        ## Add the specs from the subclass
        if argument_spec:
            self.argument_spec.update(argument_spec)

        self.module = AnsibleModule(
            argument_spec=self.argument_spec,
            supports_check_mode=supports_check_mode,
            mutually_exclusive=mutually_exclusive,
            required_together=required_together,
            required_one_of=required_one_of,
            required_if=required_if,
        )

        if not HAS_AUTHENTIK_CLIENT:
            self.module.fail_json(
                msg=missing_required_lib("authentik_client"),
                exception=AUTHENTIK_CLIENT_IMPORT_ERROR,
            )

        self.client = None

        try:
            self.client = AuthentikClient(
                host=self.module.params["server_url"],
                token=self.module.params["api_token"],
                verify_ssl=self.module.params["verify_ssl"],
            )

            result = self.exec_module(**self.module.params)
        except AuthentikClientError as exc:
            self.module.fail_json(msg=str(exc))
            return

        except Exception as exc:
            self.module.fail_json(msg=f"Unexpected error: {exc}")
            return

        finally:
            # A failure here must never replace/mask whatever just happened in
            # the try/except above - an exception raised inside `finally`
            # supersedes one already propagating from `except` (e.g. the
            # fail_json() calls above raise SystemExit, which this would
            # otherwise silently swallow and replace).
            if self.client is not None:
                with contextlib.suppress(Exception):
                    self.client.close()

        self.module.exit_json(**result)

    def exec_module(self, **kwargs):
        try:
            current = self.get_resource()
        except ApiException as e:
            match e.status:
                case 404:
                    current = None
                case _:
                    raise

        if self.params["state"] == "absent":
            return self.ensure_absent(current)

        return self.ensure_present(current)

    # Properties
    @property
    def params(self):
        return self.module.params

    @property
    def check_mode(self):
        return self.module.check_mode

    def fail(self, msg: str, **kwargs):
        self.module.fail_json(msg=msg, **kwargs)

    # Ansible module result helpers
    def ensure_present(self, current):
        if current is None:
            if self.check_mode:
                return {"changed": True}

            resource = self.create_resource()

            return {
                "changed": True,
                self.RESOURCE_NAME: self.serialize(resource),
            }

        changes = self.diff(current)

        if not changes:
            return {
                "changed": False,
                self.RESOURCE_NAME: self.serialize(current),
            }

        if self.check_mode:
            return {
                "changed": True,
                self.RESOURCE_NAME: self.serialize(current),
            }

        resource = self.update_resource(current, changes)

        return {
            "changed": True,
            self.RESOURCE_NAME: self.serialize(resource),
        }

    def diff(self, current):
        """Return only the desired fields that differ from the current resource."""
        desired = self.desired_state()
        current_dict = self.serialize(current) or {}

        return {
            key: value
            for key, value in desired.items()
            if value is not None and current_dict.get(key) != value
        }

    def ensure_absent(self, current):
        if current is None:
            return {
                "changed": False,
            }

        if not self.check_mode:
            self.delete_resource(current)

        return {
            "changed": True,
        }

    # Contracts
    ## These methods MUST be implemented by subclasses
    def get_resource(self, resource_id=None):
        raise NotImplementedError(f"{self.__class__.__name__} must implement get_resource()")

    def create_resource(self):
        raise NotImplementedError(f"{self.__class__.__name__} must implement create_resource()")

    def update_resource(self, current, changes):
        raise NotImplementedError(f"{self.__class__.__name__} must implement update_resource()")

    def delete_resource(self, current):
        raise NotImplementedError(f"{self.__class__.__name__} must implement delete_resource()")

    def desired_state(self):
        raise NotImplementedError(f"{self.__class__.__name__} must implement desired_state()")

    def serialize(self, resource):
        if resource is None:
            return None

        if hasattr(resource, "to_dict"):
            data = resource.to_dict()
            # authentik_client's generated to_dict() drops OpenAPI `readOnly`
            # fields, which includes `pk` on every model (Group, User, ...).
            # `resource.pk` itself is always present though, and callers rely
            # on being able to chain it (e.g. a group's `parents`/`users`
            # reference another resource's pk) - put it back.
            if "pk" not in data and hasattr(resource, "pk"):
                data["pk"] = resource.pk
            # to_dict() itself leaves other UUID-typed fields (e.g. a Group's
            # own `parents` list) as raw uuid.UUID objects too - sanitize the
            # whole result so it's always safe to return from exit_json().
            return _json_safe(data)

        return resource
