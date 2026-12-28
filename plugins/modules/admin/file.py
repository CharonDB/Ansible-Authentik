#!/usr/bin/python
# See file.yml for full module documentation

from pathlib import Path

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule


MODULE_ARGS = {
    "name": {"type": "str", "required": True},
    "src": {"type": "path"},
    "usage": {"type": "str", "choices": ["media"], "default": "media"},
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikFileModule(AuthentikBaseModule):
    RESOURCE_NAME = "file"

    def __init__(self):
        super().__init__(argument_spec=MODULE_ARGS, supports_check_mode=True)

    def exec_module(self, **kwargs):
        self.name = self.params["name"].strip()
        if not self.name:
            self.fail("name must contain a file name")
        return super().exec_module(**kwargs)

    def _usage(self):
        from authentik_client import UsageEnum

        return UsageEnum(self.params["usage"])

    def get_resource(self):
        files = self.client.admin.admin_file_list(
            manageable_only=True,
            search=self.name.lower(),
            usage=self._usage(),
        )
        return next((file for file in files if file.name == self.name), None)

    def ensure_present(self, current):
        if current is None:
            src = self.params["src"]
            if src is None or not Path(src).is_file():
                self.fail("src must point to a local file when uploading a new file")
        return super().ensure_present(current)

    def desired_state(self):
        return {"name": self.name}

    def create_resource(self):
        self.client.admin.admin_file_create(
            file=self.params["src"],
            name=self.name,
            usage=self.params["usage"],
        )
        return self.get_resource()

    def delete_resource(self, current):
        self.client.admin.admin_file_destroy(name=current.name, usage=self._usage())


def main():
    AuthentikFileModule()


if __name__ == "__main__":
    main()
