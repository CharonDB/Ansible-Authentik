from __future__ import annotations

import datetime
import decimal
import re
import uuid
from collections.abc import Mapping
from enum import Enum

from ansible.errors import AnsibleError
from ansible.plugins.lookup import LookupBase

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_client import (
        AuthentikClient,
        AuthentikClientError,
    )
except ImportError:
    from plugins.module_utils.authentik_client import (
        AuthentikClient,
        AuthentikClientError,
    )


class LookupValidationError(AnsibleError):
    """A public diagnostic built from fixed messages and option names only."""


class AuthentikLookupModule(LookupBase):
    """Domain-neutral connection and result handling for Authentik lookups."""

    def run(self, terms, variables=None, **kwargs):
        # Lookup variables can still contain templates when Ansible resolves options.
        # Avoid evaluating unrelated variables or credentials overridden by the caller.
        connection_vars = {}
        for option in ("server_url", "api_token", "verify_ssl"):
            name = f"authentik_{option}"
            if option not in kwargs and variables is not None and name in variables:
                value = variables[name]
                connection_vars[name] = self._templar.template(value) if self._templar else value
        self.set_options(var_options=connection_vars, direct=kwargs)

        server_url = self.get_option("server_url")
        api_token = self.get_option("api_token")
        verify_ssl = self.get_option("verify_ssl")

        if not server_url:
            raise AnsibleError("'server_url' is required for Authentik lookups.")
        if not api_token:
            raise AnsibleError("'api_token' is required for Authentik lookups.")

        self.client = None
        try:
            if verify_ssl is None:
                self.client = AuthentikClient(host=server_url, token=api_token)
            else:
                self.client = AuthentikClient(
                    host=server_url,
                    token=api_token,
                    verify_ssl=verify_ssl,
                )
            response = self.exec_lookup(terms)
            return [self.serialize_results(self.extract_results(response))]
        except (AuthentikClientError, AnsibleError) as exc:
            message = self._sanitize_error_message(str(exc), api_token)
            raise AnsibleError(message or "Authentik lookup failed.") from None
        except Exception as exc:
            raise AnsibleError(self._api_error_message(exc)) from None
        finally:
            if self.client is not None:
                try:
                    self.client.close()
                except Exception as exc:
                    message = self._sanitize_error_message(str(exc), api_token)
                    raise AnsibleError(f"Unable to close the Authentik client: {message}") from None

    def exec_lookup(self, terms):
        """Return the SDK response for this lookup."""
        raise NotImplementedError(f"{self.__class__.__name__} must implement exec_lookup()")

    @staticmethod
    def extract_results(response):
        if response is None:
            return []
        if isinstance(response, list):
            return response
        if isinstance(response, tuple):
            return list(response)
        if isinstance(response, Mapping):
            results = response.get("results")
        else:
            results = getattr(response, "results", None)
        if results is None:
            return []
        if isinstance(results, (str, bytes, Mapping)):
            return []
        try:
            return list(results)
        except TypeError:
            return []

    @staticmethod
    def _json_safe(value):
        if value is None or isinstance(value, (bool, int, float, str)):
            return value
        if isinstance(value, uuid.UUID):
            return str(value)
        if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
            return value.isoformat()
        if isinstance(value, decimal.Decimal):
            return str(value)
        if isinstance(value, Enum):
            return AuthentikLookupModule._json_safe(value.value)
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        if isinstance(value, Mapping):
            return {str(key): AuthentikLookupModule._json_safe(item) for key, item in value.items()}
        if isinstance(value, (list, tuple, set, frozenset)):
            return [AuthentikLookupModule._json_safe(item) for item in value]
        to_dict = getattr(value, "to_dict", None)
        if callable(to_dict):
            try:
                return AuthentikLookupModule._json_safe(to_dict())
            except (AttributeError, TypeError, ValueError):
                pass
        return str(value)

    @staticmethod
    def serialize_results(results):
        return [AuthentikLookupModule._json_safe(result) for result in results]

    @staticmethod
    def _sanitize_error_message(message, api_token=None):
        if not isinstance(message, str):
            message = str(message)
        if api_token:
            message = message.replace(str(api_token), "[REDACTED]")
        message = re.sub(
            r"(?i)\bauthorization\b\s*[:=]\s*(?:bearer|basic)\s+[^\s,'\";}]+",
            "authorization=[REDACTED]",
            message,
        )
        message = re.sub(
            r"(?i)\b(api[_-]?token|access[_-]?token|token|authorization|password)\b\s*[:=]\s*[^\s,'\";}]+",
            r"\1=[REDACTED]",
            message,
        )
        return message

    def _api_error_message(self, exc):
        api_token = self.get_option("api_token")
        reason = getattr(exc, "reason", None)
        status = getattr(exc, "status", None)
        detail = reason if reason else str(exc)
        detail = self._sanitize_error_message(detail, api_token)

        prefix = f"Authentik API error (HTTP {status})" if status else "Authentik API error"
        if detail:
            return f"{prefix}: {detail}"
        return prefix

    def get_query_params(self, params):
        query_kwargs = {}

        for param in params:
            value = self.get_option(param)
            if value is not None:
                # Iterate Ansible lazy lists before SDK validation reads their raw entries.
                query_kwargs[param] = list(value) if isinstance(value, list) else value

        return query_kwargs

    def fetch_pages(self, fetch, **params):
        """Collect results unless the caller requested a single page."""
        for key in ("page", "page_size"):
            if key in params and (isinstance(params[key], bool) or params[key] < 1):
                raise LookupValidationError(f"{key} must be a positive integer.")
        response = fetch(**params)
        if "page" in params or not self.get_option("all_pages"):
            return response

        results = list(response.results)
        page = 1
        while next_page := response.pagination.next:
            if next_page <= page or not float(next_page).is_integer():
                raise LookupValidationError("Authentik returned a non-advancing page number.")
            page = int(next_page)
            response = fetch(page=page, **params)
            results.extend(response.results)
        return results

    def get_selector(self, terms, option):
        """Accept a single string as either a positional term or a named selector."""
        value = self.get_option(option)
        if terms:
            if len(terms) != 1 or value is not None:
                raise LookupValidationError(
                    f"Specify exactly one {option}, as a term or an option."
                )
            value = terms[0]
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise LookupValidationError(f"Provide a non-empty {option}.")
        return value


class AuthentikModelLookupModule(AuthentikLookupModule):
    """Serialize SDK models with their read-only fields, including primary keys."""

    @staticmethod
    def serialize_results(results):
        return [item.model_dump(mode="json") for item in results]
