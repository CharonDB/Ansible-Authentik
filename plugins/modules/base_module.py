from __future__ import absolute_import, division, print_function

__metaclass__ = type

import traceback
import importlib
from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils._text import to_text

try:
    from plugins.module_utils.authentik import (
        AuthentikConnection,
        AuthentikError,
        AuthentikManager,
    )

    HAS_LIB = True

except ImportError:
    try:
        _authentik_utils = importlib.import_module(
            "ansible_collections.authentik.authentik.plugins.module_utils.authentik"
        )
        AuthentikConnection = _authentik_utils.AuthentikConnection
        AuthentikError = _authentik_utils.AuthentikError
        AuthentikManager = _authentik_utils.AuthentikManager
        HAS_LIB = True
    except ImportError:
        HAS_LIB = False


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
            argument_spec=module_args,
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
