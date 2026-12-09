from __future__ import annotations

from functools import cached_property
from urllib.parse import urlparse

try:
    import authentik_client
    from authentik_client.rest import ApiException

    HAS_AUTHENTIK_CLIENT = True
    AUTHENTIK_CLIENT_IMPORT_ERROR = None
except ImportError as exc:
    authentik_client = None
    ApiException = Exception

    HAS_AUTHENTIK_CLIENT = False
    AUTHENTIK_CLIENT_IMPORT_ERROR = exc


class AuthentikClientError(Exception):
    """Base exception for Authentik client errors."""


class AuthentikClientConfigurationError(AuthentikClientError):
    """Exception raised for configuration errors in the Authentik client."""


class AuthentikClient:
    API_PATH = "/api/v3"

    def __init__(self, host, token, verify_ssl=True):
        if not HAS_AUTHENTIK_CLIENT:
            raise AuthentikClientConfigurationError(
                "The 'authentik-client' Python package is required."
            ) from AUTHENTIK_CLIENT_IMPORT_ERROR
        if not host:
            raise AuthentikClientConfigurationError("Authentik host must be provided.")
        if not token:
            raise AuthentikClientConfigurationError("Authentik token must be provided.")

        self.host = self._normalize_host(host)
        self.verify_ssl = verify_ssl

        self.configuration = authentik_client.Configuration(
            host=self.host,
            access_token=token,
        )
        self.configuration.verify_ssl = verify_ssl

        self.api_client = authentik_client.ApiClient(self.configuration)

    @classmethod
    def _normalize_host(cls, host: str) -> str:
        host = host.strip().rstrip("/")

        parsed = urlparse(host)

        if parsed.scheme not in ("http", "https"):
            raise AuthentikClientConfigurationError(
                "Authentik host must start with http:// or https://"
            )

        if not parsed.netloc:
            raise AuthentikClientConfigurationError(f"Invalid Authentik host: {host}")

        if host.endswith(cls.API_PATH):
            return host

        return f"{host}{cls.API_PATH}"

    @cached_property
    def core(self):
        return authentik_client.CoreApi(self.api_client)

    @cached_property
    def admin(self):
        return authentik_client.AdminApi(self.api_client)

    @cached_property
    def providers(self):
        return authentik_client.ProvidersApi(self.api_client)

    @cached_property
    def policies(self):
        return authentik_client.PoliciesApi(self.api_client)

    @cached_property
    def flows(self):
        return authentik_client.FlowsApi(self.api_client)

    @cached_property
    def stages(self):
        return authentik_client.StagesApi(self.api_client)

    @cached_property
    def sources(self):
        return authentik_client.SourcesApi(self.api_client)

    @cached_property
    def outposts(self):
        return authentik_client.OutpostsApi(self.api_client)

    def close(self) -> None:
        # authentik_client's generated ApiClient (openapi-generator, sync/urllib3
        # variant) has no close()/pool teardown of its own to call.
        # This needs to be guarded to stay safe across SDK versions that may add one.
        if self.api_client is not None and hasattr(self.api_client, "close"):
            self.api_client.close()

    def __enter__(self) -> AuthentikClient:
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()
