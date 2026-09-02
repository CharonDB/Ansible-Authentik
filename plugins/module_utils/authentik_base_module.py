from __future__ import annotations

from ansible.module_utils.basic import (
    AnsibleModule,
    env_fallback,
    missing_required_lib,
)

from ansible_collections.charond.authentik.plugins.module_utils.authentik_client import (
    AuthentikClient,
    HAS_AUTHENTIK_CLIENT,
    AUTHENTIK_CLIENT_IMPORT_ERROR,
    AuthentikClientError,
)

AUTHENTIK_COMMON_ARGS = dict(
    server_url=dict(
        type="str", required=True, fallback=env_fallback("AUTHENTIK_SERVER_URL")
    ),
    api_token=dict(
        type="str",
        required=False,
        no_log=True,
        fallback=env_fallback("AUTHENTIK_API_TOKEN"),
    ),
    verify_ssl=dict(type="bool", default=True),
)

class AuthentikBaseModule:
    def __init__(self, argument_spec=None, supports_check_mode=False, mutually_exclusive=None, required_together=None,requires_one_of=None,required_if=None):
        spec = dict(AUTHENTIK_COMMON_ARGS)
        if argument_spec:
            spec.update(argument_spec)
        
        self.module = AnsibleModule(
            argument_spec=spec,
            supports_check_mode=supports_check_mode,
            mutually_exclusive=mutually_exclusive,
            required_together=required_together,
            requires_one_of=requires_one_of,
            required_if=required_if,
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

        except Exception as exc:
            self.module.fail_json(
                msg=f"Unexpected error: {exc}"
            )

        finally:
            if self.client is not None:
                self.client.close()

    def exec_module(self, **kwargs):
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement exec_module()"
        )

    @property
    def params(self):
        return self.module.params

    @property
    def check_mode(self):
        return self.module.check_mode

    def fail(self, msg: str, **kwargs):
        self.module.fail_json(msg=msg, **kwargs)