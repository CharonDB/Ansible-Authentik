from __future__ import absolute_import, division, print_function

__metaclass__ = type

import traceback
from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils._text import to_text

try:
    from ansible_collections.authentik.authentik.plugins.module_utils.authentik import (
        AuthentikConnection,
        AuthentikError,
        AuthentikManager,
    )

    HAS_LIB = True

except ImportError:
    try:
        from plugins.module_utils.authentik import (
            AuthentikConnection,
            AuthentikError,
            AuthentikManager,
        )

        HAS_LIB = True
    except ImportError:
        HAS_LIB = False


DEFAULT_MODULE_ARGS = dict(
    server_url=dict(type="str", required=True),
    api_token=dict(type="str", required=False, no_log=True),
    api_token_id=dict(type="str", required=False),
    verify_ssl=dict(type="bool", default=True),
    timeout=dict(type="int", default=30),
    state=dict(type="str", choices=["present", "absent"], default="present"),
)

class AuthentikBaseModule:
    """Base class for Authentik Ansible modules"""

    def ensure_present(self) -> dict:
        # Logic to ensure the application is present, should be implemented by child classes
        NotImplementedError("ensure_present must be implemented by child classes")

    def ensure_absent(self) -> dict:
        # Logic to ensure the application is absent, should be implemented by child classes
        NotImplementedError("ensure_absent must be implemented by child classes")

    def gather_facts(self) -> dict:
        # Logic to gather facts about the application, should be implemented by child classes
        NotImplementedError("gather_facts must be implemented by child classes")

    def _initialize_manager(self, module):
        return AuthentikManager(module)

    def __init__(
        self,
        module_args: dict = None,
        check_mode: bool = False,
        required_if: list = None,
    ):
        module = AnsibleModule(
            argument_spec={**DEFAULT_MODULE_ARGS, **(module_args or {})},
            supports_check_mode=check_mode,
            required_if=required_if,
        )

        if not HAS_LIB:
            module.fail_json(msg="Missing required library")

        self.manager = self._initialize_manager(module)
        self.module = module

    def run(self):
        try:
            if self.module.params["state"] == "present":
                result = self.ensure_present()
            elif self.module.params["state"] == "absent":
                result = self.ensure_absent()
            else:
                result = self.gather_facts()
        except Exception as e:
            self.module.fail_json(msg=to_text(e), exception=traceback.format_exc())

        self.module.exit_json(**result)
