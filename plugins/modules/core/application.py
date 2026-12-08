#!/usr/bin/python

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule

try:
    from authentik_client import ApplicationRequest, PatchedApplicationRequest
except ImportError:
    ApplicationRequest = None
    PatchedApplicationRequest = None


MODULE_ARGS = {
    "slug": {"type": "str", "required": True},
    "name": {"type": "str", "required": False},
    "provider": {"type": "int", "required": False},
    "backchannel_providers": {"type": "list", "elements": "int", "required": False},
    "open_in_new_tab": {"type": "bool", "required": False},
    "meta_launch_url": {"type": "str", "required": False},
    "meta_icon": {"type": "str", "required": False},
    "meta_description": {"type": "str", "required": False},
    "meta_publisher": {"type": "str", "required": False},
    "policy_engine_mode": {"type": "str", "choices": ["any", "all"], "required": False},
    "group": {"type": "str", "required": False},
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikApplicationModule(AuthentikBaseModule):
    RESOURCE_NAME = "application"

    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True
        )

    def get_resource(self):
        response = self.client.core.core_applications_list(
            slug=self.params["slug"]
        )

        if len(response.results) == 0:
            return None

        if len(response.results) > 1:
            self.fail(f"Multiple applications found with slug '{self.params['slug']}'")
        
        return response.results[0]

    def create_resource(self):
        request = ApplicationRequest(
            slug=self.params["slug"],
            name=self.params["name"],
            provider=self.params["provider"],
            backchannel_providers=self.params["backchannel_providers"],
            open_in_new_tab=self.params["open_in_new_tab"],
            meta_launch_url=self.params["meta_launch_url"],
            meta_icon=self.params["meta_icon"],
            meta_description=self.params["meta_description"],
            meta_publisher=self.params["meta_publisher"],
            policy_engine_mode=self.params["policy_engine_mode"],
            group=self.params["group"],
        )
        return self.client.core.core_applications_create(application_request=request)

    def update_resource(self, current, changes):
        request = PatchedApplicationRequest(**changes)

        return self.client.core.core_applications_partial_update(
            slug=current.slug,
            patched_application_request=request,
        )

    def delete_resource(self, current):
        self.client.core.core_applications_destroy(slug=current.slug)

    def desired_state(self):
        return {
            "slug": self.params["slug"],
            "name": self.params["name"],
            "provider": self.params["provider"],
            "backchannel_providers": self.params["backchannel_providers"],
            "open_in_new_tab": self.params["open_in_new_tab"],
            "meta_launch_url": self.params["meta_launch_url"],
            "meta_icon": self.params["meta_icon"],
            "meta_description": self.params["meta_description"],
            "meta_publisher": self.params["meta_publisher"],
            "policy_engine_mode": self.params["policy_engine_mode"],
            "group": self.params["group"],
        }


def main():
    AuthentikApplicationModule()


if __name__ == "__main__":
    main()
