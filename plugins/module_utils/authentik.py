from __future__ import absolute_import, division, print_function

__metaclass__ = type


try:
    import authentik_client

    HAS_AUTHENTIK_PYTHON_CLIENT = True
except ImportError:
    HAS_AUTHENTIK_PYTHON_CLIENT = False

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils._text import to_text


class AuthentikError(Exception):
    """Base class for Authentik API exceptions."""

    pass


class AuthentikAuthError(AuthentikError):
    """Authentication error for Authentik API."""

    pass


class AuthentikAPIError(AuthentikError):
    """General API error for Authentik API."""

    pass


class AuthentikManager:
    """Base class for Authentik API connections and common operations."""

    def __init__(self, module: AnsibleModule):
        self.module = module
        self.server_url = None
        self.api_token = None
        self.api_token_id = None
        self.verify_ssl = True
        self.timeout = 30
        self.session = None

        self._validate_requirements()
        self._parse_provider_params()

    def _validate_requirements(self):
        if not HAS_AUTHENTIK_PYTHON_CLIENT:
            self.module.fail_json(
                msg="The 'authentik_client' library is required for this module."
            )

    def _parse_provider_params(self):
        self.server_url = self.module.params.get("server_url")
        self.api_token = self.module.params.get("api_token")
        self.api_token_id = self.module.params.get("api_token_id")
        self.verify_ssl = self.module.params.get("verify_ssl", True)
        self.timeout = self.module.params.get("timeout", 30)

        if not self.server_url:
            self.module.fail_json(msg="The 'server_url' parameter is required.")
        if not (self.api_token or self.api_token_id):
            self.module.fail_json(
                msg="Either 'api_token' or 'api_token_id' parameter is required."
            )

    def _setup_session(self):
        authentik_config = authentik_client.Configuration(
            host=self.server_url,
            access_token=self.api_token,
        )
        try:
            self.session = authentik_client.ApiClient(authentik_config)

        except Exception as e:
            self.module.fail_json(
                msg="Failed to establish connection to Authentik API: {}".format(
                    to_text(e)
                )
            )

    def core(self) -> authentik_client.CoreApi:
        if not self.session:
            self._setup_session()
        return authentik_client.CoreApi(self.session)


class AuthentikCRUD:
    """Base class for Authentik CRUD operations, to be extended by specific resource managers"""
