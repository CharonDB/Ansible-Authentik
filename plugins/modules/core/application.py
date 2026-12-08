#!/usr/bin/python

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.uuid_utils import (
        ensure_uuid_list,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule
    from plugins.module_utils.uuid_utils import (
        ensure_uuid_list,
    )

try:
    from authentik_client import ApplicationRequest, PatchedApplicationRequest
except ImportError:
    ApplicationRequest = None
    PatchedApplicationRequest = None


MODULE_ARGS = {
    "slug": {"type": "str", "required": True},
    "name": {"type": "str", "required": False},
    "provider": {"type": "str", "required": False},
    "backchannel_providers": {"type": "list", "elements": "str", "required": False},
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
        response = self.client.core.core_applications_retrieve(
            slug=self.params["slug"]
        )

        if response is None:
            return None

        return response

    def create_resource(self):
        kwargs = {
            "slug": self.params["slug"],
            "name": self.params["name"],
        }
        
        if self.params["provider"]:
            kwargs["provider"] = self._resolve_provider_name(self.params["provider"])
        
        if self.params["backchannel_providers"]:
            kwargs["backchannel_providers"] = self._resolve_provider_names(self.params["backchannel_providers"])
        
        if self.params["open_in_new_tab"] is not None:
            kwargs["open_in_new_tab"] = self.params["open_in_new_tab"]
        
        if self.params["meta_launch_url"]:
            kwargs["meta_launch_url"] = self.params["meta_launch_url"]
        
        if self.params["meta_icon"]:
            kwargs["meta_icon"] = self.params["meta_icon"]
        
        if self.params["meta_description"]:
            kwargs["meta_description"] = self.params["meta_description"]
        
        if self.params["meta_publisher"]:
            kwargs["meta_publisher"] = self.params["meta_publisher"]
        
        if self.params["policy_engine_mode"]:
            kwargs["policy_engine_mode"] = self.params["policy_engine_mode"]
        
        if self.params["group"]:
            kwargs["group"] = self.params["group"]
        
        request = ApplicationRequest(**kwargs)
        return self.client.core.core_applications_create(application_request=request)

    def update_resource(self, current, changes):
        # Process changes to resolve provider names
        processed_changes = {}
        for key, value in changes.items():
            if key == "provider" and value:
                processed_changes[key] = self._resolve_provider_name(value)
            elif key == "backchannel_providers" and value:
                processed_changes[key] = self._resolve_provider_names(value)
            elif value is not None:
                processed_changes[key] = value
        
        request = PatchedApplicationRequest(**processed_changes)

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
            "provider": self._resolve_provider_name(self.params["provider"]) if self.params["provider"] else None,
            "backchannel_providers": [str(p) for p in self._resolve_provider_names(self.params["backchannel_providers"])] if self.params["backchannel_providers"] else None,
            "open_in_new_tab": self.params["open_in_new_tab"],
            "meta_launch_url": self.params["meta_launch_url"],
            "meta_icon": self.params["meta_icon"],
            "meta_description": self.params["meta_description"],
            "meta_publisher": self.params["meta_publisher"],
            "policy_engine_mode": self.params["policy_engine_mode"],
            "group": self.params["group"],
        }

    def _resolve_provider_name(self, provider_name):
        """Resolve a provider name to its ID. Returns None if provider_name is None."""
        import uuid as uuid_module
        
        if provider_name is None:
            return None
        
        # Try to parse as integer first
        try:
            return int(provider_name)
        except (ValueError, TypeError):
            pass
        
        # Try to parse as UUID
        if isinstance(provider_name, uuid_module.UUID):
            return provider_name
        
        if isinstance(provider_name, str):
            try:
                return uuid_module.UUID(provider_name)
            except ValueError:
                pass
        
        # Look up by name
        response = self.client.providers.providers_oauth2_list(name=provider_name)
        
        if len(response.results) == 0:
            self.fail(f"OAuth2 provider with name '{provider_name}' not found")
        
        if len(response.results) > 1:
            self.fail(f"Multiple OAuth2 providers found with name '{provider_name}'")
        
        return response.results[0].pk

    def _resolve_provider_names(self, provider_names):
        """Resolve a list of provider names to their IDs."""
        if not provider_names:
            return None
        
        return [self._resolve_provider_name(name) for name in provider_names]

    def diff(self, current):
        """Return only the desired fields that differ from the current resource."""
        desired = self.desired_state()
        current_dict = self.serialize(current) or {}

        changes = {}
        for key, value in desired.items():
            if value is None:
                continue

            current_value = current_dict.get(key)

            if current_value != value:
                changes[key] = value

        return changes

    def _ensure_uuid_list(self, values):
        """Wrapper for UUID list conversion from module_utils."""
        return ensure_uuid_list(values)


def main():
    AuthentikApplicationModule()


if __name__ == "__main__":
    main()
