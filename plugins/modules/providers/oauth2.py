#!/usr/bin/python
# See oauth2.yml for full module documentation

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
    from ansible_collections.charondb.authentik.plugins.module_utils.uuid_utils import (
        ensure_uuid,
        ensure_uuid_list,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule
    from plugins.module_utils.uuid_utils import (
        ensure_uuid,
        ensure_uuid_list,
    )

try:
    from authentik_client import (
        ApiException,
        OAuth2ProviderRequest,
        PatchedOAuth2ProviderRequest,
    )
except ImportError:
    ApiException = None
    OAuth2ProviderRequest = None
    PatchedOAuth2ProviderRequest = None


MODULE_ARGS = {
    "name": {"type": "str", "required": True},
    "client_id": {"type": "str", "required": False},
    "client_secret": {"type": "str", "required": False, "no_log": True},
    "include_client_secret": {"type": "bool", "default": False},
    "client_type": {"type": "str", "choices": ["confidential", "public"], "required": False},
    "authorization_flow": {"type": "str", "required": False},
    "authentication_flow": {"type": "str", "required": False},
    "invalidation_flow": {"type": "str", "required": False},
    "redirect_uris": {"type": "list", "elements": "str", "required": False},
    "logout_uri": {"type": "str", "required": False},
    "logout_method": {
        "type": "str",
        "choices": ["backchannel", "frontchannel"],
        "required": False,
    },
    "sub_mode": {
        "type": "str",
        "choices": ["hashed_user_id", "user_username", "user_email", "user_upn"],
        "required": False,
    },
    "issuer_mode": {
        "type": "str",
        "choices": ["per_provider", "global"],
        "required": False,
    },
    "access_code_validity": {"type": "str", "required": False},
    "access_token_validity": {"type": "str", "required": False},
    "refresh_token_validity": {"type": "str", "required": False},
    "refresh_token_threshold": {"type": "str", "required": False},
    "include_claims_in_id_token": {"type": "bool", "required": False},
    "signing_key": {"type": "str", "required": False},
    "encryption_key": {"type": "str", "required": False},
    "property_mappings": {"type": "list", "elements": "str", "required": False},
    "jwt_federation_sources": {"type": "list", "elements": "str", "required": False},
    "jwt_federation_providers": {"type": "list", "elements": "int", "required": False},
    "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
}


class AuthentikOAuth2ProviderModule(AuthentikBaseModule):
    RESOURCE_NAME = "provider"

    def __init__(self):
        super().__init__(
            argument_spec=MODULE_ARGS,
            supports_check_mode=True,
        )

    def exec_module(self, **kwargs):
        try:
            result = super().exec_module(**kwargs)
        except Exception as exc:
            self._fail_request("OAuth2 provider request", exc)

        # Compare real values for idempotency, then mask only the returned copy.
        provider = result.get(self.RESOURCE_NAME)
        reveal_secret = self.params["include_client_secret"] and not self.check_mode
        if not reveal_secret and provider and provider.get("client_secret") is not None:
            provider["client_secret"] = "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"
        return result

    def _fail_request(self, operation, exc):
        # SDK errors and validation failures can embed raw provider data.
        # Avoid including the active exception in Ansible's optional traceback.
        if isinstance(exc, ApiException) and isinstance(exc.status, int):
            detail = f"HTTP {exc.status}"
        else:
            detail = type(exc).__name__
        self.module.fail_json(msg=f"{operation} failed ({detail})", exception=None)

    def get_resource(self):
        response = self.client.providers.providers_oauth2_list(
            name=self.params["name"],
        )

        if len(response.results) == 0:
            return None

        if len(response.results) > 1:
            self.fail(f"Multiple OAuth2 providers found with name '{self.params['name']}'")

        return response.results[0]

    def create_resource(self):
        # Validate required fields for creation
        if not self.params["authorization_flow"]:
            self.fail("authorization_flow is required when creating an OAuth2 provider")
        if not self.params["invalidation_flow"]:
            self.fail("invalidation_flow is required when creating an OAuth2 provider")

        kwargs = {
            "name": self.params["name"],
            "authorization_flow": self._resolve_flow_slug(self.params["authorization_flow"]),
            "invalidation_flow": self._resolve_flow_slug(self.params["invalidation_flow"]),
            "redirect_uris": self._build_redirect_uris() or [],
        }

        # Only add optional parameters if they have values
        optional_params = {
            "client_id": self.params["client_id"],
            "client_secret": self.params["client_secret"],
            "client_type": self.params["client_type"],
            "authentication_flow": self._resolve_flow_slug(self.params["authentication_flow"]),
            "logout_uri": self.params["logout_uri"],
            "logout_method": self.params["logout_method"],
            "sub_mode": self.params["sub_mode"],
            "issuer_mode": self.params["issuer_mode"],
            "access_code_validity": self.params["access_code_validity"],
            "access_token_validity": self.params["access_token_validity"],
            "refresh_token_validity": self.params["refresh_token_validity"],
            "refresh_token_threshold": self.params["refresh_token_threshold"],
            "include_claims_in_id_token": self.params["include_claims_in_id_token"],
            "signing_key": self._ensure_uuid(self.params["signing_key"]),
            "encryption_key": self._ensure_uuid(self.params["encryption_key"]),
            "property_mappings": self._ensure_uuid_list(self.params["property_mappings"]),
            "jwt_federation_sources": self._ensure_uuid_list(self.params["jwt_federation_sources"]),
            "jwt_federation_providers": self.params["jwt_federation_providers"],
        }

        # Filter out None values
        for key, value in optional_params.items():
            if value is not None:
                kwargs[key] = value

        request = OAuth2ProviderRequest(**kwargs)

        return self.client.providers.providers_oauth2_create(o_auth2_provider_request=request)

    def update_resource(self, current, changes):
        # Process changes to resolve flow slugs and build redirect URIs
        processed_changes = {}
        for key, value in changes.items():
            if key in ["authorization_flow", "authentication_flow", "invalidation_flow"]:
                processed_changes[key] = self._resolve_flow_slug(value)
            elif key == "redirect_uris":
                processed_changes[key] = self._build_redirect_uris_from_params(value)
            else:
                processed_changes[key] = value

        # Filter out None values
        processed_changes = {k: v for k, v in processed_changes.items() if v is not None}

        request = PatchedOAuth2ProviderRequest(**processed_changes)

        return self.client.providers.providers_oauth2_partial_update(
            id=current.pk,
            patched_o_auth2_provider_request=request,
        )

    def delete_resource(self, current):
        self.client.providers.providers_oauth2_destroy(id=current.pk)

    def desired_state(self):
        def convert_to_string(val):
            """Convert UUID/int lists to string lists"""
            if val is None:
                return None
            if isinstance(val, (list, tuple)):
                return [str(v) if hasattr(v, "__str__") else v for v in val]
            return str(val) if hasattr(val, "__str__") else val

        # Extract just the URLs from redirect_uris for comparison
        redirect_uris_list = self.params["redirect_uris"] or []

        return {
            "name": self.params["name"],
            "client_id": self.params["client_id"],
            "client_secret": self.params["client_secret"],
            "client_type": self.params["client_type"],
            "authorization_flow": convert_to_string(
                self._resolve_flow_slug(self.params["authorization_flow"])
            ),
            "authentication_flow": convert_to_string(
                self._resolve_flow_slug(self.params["authentication_flow"])
            ),
            "invalidation_flow": convert_to_string(
                self._resolve_flow_slug(self.params["invalidation_flow"])
            ),
            "redirect_uris": redirect_uris_list if redirect_uris_list else None,
            "logout_uri": self.params["logout_uri"],
            "logout_method": self.params["logout_method"],
            "sub_mode": self.params["sub_mode"],
            "issuer_mode": self.params["issuer_mode"],
            "access_code_validity": self.params["access_code_validity"],
            "access_token_validity": self.params["access_token_validity"],
            "refresh_token_validity": self.params["refresh_token_validity"],
            "refresh_token_threshold": self.params["refresh_token_threshold"],
            "include_claims_in_id_token": self.params["include_claims_in_id_token"],
            "signing_key": convert_to_string(self._ensure_uuid(self.params["signing_key"])),
            "encryption_key": convert_to_string(self._ensure_uuid(self.params["encryption_key"])),
            "property_mappings": [
                str(v) for v in self._ensure_uuid_list(self.params["property_mappings"])
            ]
            if self._ensure_uuid_list(self.params["property_mappings"])
            else None,
            "jwt_federation_sources": [
                str(v) for v in self._ensure_uuid_list(self.params["jwt_federation_sources"])
            ]
            if self._ensure_uuid_list(self.params["jwt_federation_sources"])
            else None,
            "jwt_federation_providers": self.params["jwt_federation_providers"],
        }

    def diff(self, current):
        """Return only the desired fields that differ from the current resource."""
        desired = self.desired_state()
        current_dict = self.serialize(current) or {}

        changes = {}
        for key, value in desired.items():
            if value is None:
                continue

            current_value = current_dict.get(key)

            # Special handling for redirect_uris: compare URLs only
            if key == "redirect_uris":
                current_urls = []
                if current_value:
                    # Extract URLs from dicts returned by API
                    current_urls = [
                        uri.get("url") if isinstance(uri, dict) else uri for uri in current_value
                    ]

                if current_urls != value:
                    changes[key] = value
            elif current_value != value:
                changes[key] = value

        return changes

    def _build_redirect_uris(self):
        """Build RedirectURIRequest objects from string URIs."""
        uris = self.params.get("redirect_uris") or []
        return self._build_redirect_uris_from_params(uris)

    def _build_redirect_uris_from_params(self, uris):
        """Build RedirectURIRequest objects from a list of string URIs."""
        from authentik_client.models import MatchingModeEnum, RedirectURIRequest

        if not uris:
            return None

        return [RedirectURIRequest(url=uri, matching_mode=MatchingModeEnum.STRICT) for uri in uris]

    def _resolve_flow_slug(self, slug):
        """Resolve a flow slug to its UUID. Returns None if slug is None.
        If slug is already a UUID, return it as-is."""
        import uuid as uuid_module

        if slug is None:
            return None

        # If it's already a UUID, return it as-is
        if isinstance(slug, uuid_module.UUID):
            return slug

        # If it's a UUID string, convert and return it
        if isinstance(slug, str):
            try:
                # Try to parse as UUID first
                return uuid_module.UUID(slug)
            except ValueError:
                # If it's not a UUID, treat it as a slug and look it up
                pass

        # Look up by slug
        try:
            response = self.client.flows.flows_instances_list(slug=slug)
        except Exception as exc:
            self._fail_request("OAuth2 flow lookup", exc)

        if len(response.results) == 0:
            self.fail(
                f"Flow with slug '{slug}' not found. Please verify the flow exists in your Authentik instance."
            )

        if len(response.results) > 1:
            self.fail(f"Multiple flows found with slug '{slug}'")

        return response.results[0].pk

    def _ensure_uuid(self, value):
        """Convert string to UUID if needed, return None if value is None."""
        return ensure_uuid(value)

    def _ensure_uuid_list(self, values):
        """Convert list of strings to UUID objects, return None if list is None."""
        return ensure_uuid_list(values)


def main():
    AuthentikOAuth2ProviderModule()


if __name__ == "__main__":
    main()
