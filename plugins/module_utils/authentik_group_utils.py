from __future__ import annotations

import uuid

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_client import (
        AuthentikClientError,
    )
except ImportError:
    from plugins.module_utils.authentik_client import AuthentikClientError


class GroupReferenceError(AuthentikClientError, ValueError):
    """A group name could not be resolved unambiguously."""


def resolve_group_references(core_api, values):
    """Resolve group names to UUIDs, passing existing UUIDs through unchanged."""
    if not values:
        return values

    resolved = []
    for value in values:
        try:
            uuid.UUID(str(value))
        except (ValueError, AttributeError, TypeError):
            pass
        else:
            resolved.append(value)
            continue

        response = core_api.core_groups_list(name=value)
        if len(response.results) == 1:
            resolved.append(str(response.results[0].pk))
        elif len(response.results) > 1:
            raise GroupReferenceError(
                f"Multiple groups found named '{value}' - use its UUID instead."
            )
        else:
            raise GroupReferenceError(
                f"No group found named '{value}', and it is not a valid UUID either."
            )

    return resolved
