from __future__ import annotations

import datetime
import decimal
import uuid
from collections.abc import Mapping
from enum import Enum

from ansible.errors import AnsibleError, AnsibleRequiredOptionError
from ansible.plugins.lookup import LookupBase

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_client import (
        AuthentikClient,
    )
except ImportError:
    from plugins.module_utils.authentik_client import (
        AuthentikClient,
    )


class LookupValidationError(AnsibleError):
    """A public diagnostic built from fixed messages and option names only."""


class AuthentikLookupModule(LookupBase):
    """Domain-neutral connection and result handling for Authentik lookups."""

    lookup_name = "Authentik"

    def _configure(self, variables, kwargs):
        # Lookup variables can still contain templates when Ansible resolves options.
        # Avoid evaluating unrelated variables or credentials overridden by the caller.
        connection_vars = {}
        for option in ("server_url", "api_token", "verify_ssl"):
            name = f"authentik_{option}"
            if option not in kwargs and variables is not None and name in variables:
                value = variables[name]
                connection_vars[name] = self._templar.template(value) if self._templar else value
        self.set_options(var_options=connection_vars, direct=kwargs)

    def run(self, terms, variables=None, **kwargs):
        self.client = None
        try:
            self._configure(variables, kwargs)
            server_url = self.get_option("server_url")
            api_token = self.get_option("api_token")
            verify_ssl = self.get_option("verify_ssl")
        except AnsibleRequiredOptionError:
            raise AnsibleError(f"{self.lookup_name} requires server_url and api_token.") from None
        except Exception:
            # Ansible can include the rejected value in option and template errors.
            raise AnsibleError(f"Invalid options for {self.lookup_name} lookup.") from None

        if not server_url:
            raise AnsibleError("'server_url' is required for Authentik lookups.")
        if not api_token:
            raise AnsibleError("'api_token' is required for Authentik lookups.")

        error = None
        try:
            if verify_ssl is None:
                self.client = AuthentikClient(host=server_url, token=api_token)
            else:
                self.client = AuthentikClient(
                    host=server_url, token=api_token, verify_ssl=verify_ssl
                )
            response = self.exec_lookup(terms)
            result = self.serialize_results(self.extract_results(response))
        except LookupValidationError as exc:
            error = str(exc)
        except Exception as exc:
            # SDK reasons, bodies and validation errors can contain entire records.
            error = self._api_error_message(getattr(exc, "status", None))
        finally:
            if self.client is not None:
                try:
                    self.client.close()
                except Exception:
                    if error is None:
                        error = f"Unable to close the client for {self.lookup_name} lookup."

        # Raise outside the handler so the SDK exception is not chained.
        if error is not None:
            raise AnsibleError(error)
        return [result]

    def _api_error_message(self, status):
        message = f"{self.lookup_name} lookup failed"
        if type(status) is int and 100 <= status <= 599:
            return f"{message} (HTTP {status})"
        return message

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
