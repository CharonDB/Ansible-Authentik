from __future__ import annotations

import uuid

try:
    from ansible_collections.charondb.authentik.plugins.module_utils.authentik_base_module import (
        AuthentikBaseModule,
    )
except ImportError:
    from plugins.module_utils.authentik_base_module import AuthentikBaseModule


class AuthentikCoreDomainModule(AuthentikBaseModule):
    """Base class for modules under plugins/modules/core/ - the ones built on
    Authentik's `core` API domain (users, groups, applications, tokens, ...).

    AuthentikBaseModule stays fully generic (usable by other API domains too -
    providers, flows, policies, rbac, ...); helpers for resolving
    cross-references between core-domain resources belong here instead.
    """

    def resolve_group_references(self, values):
        """Resolve a list of group references (e.g. core.user's `groups`,
        core.group's `parents`): each entry may be an exact group name or the
        group's own UUID (pk). A value that is already a valid UUID is used
        directly, with no lookup - this is what chaining a previous task's
        registered result (`{{ result.group.pk }}`) gives you, so the common
        case costs no extra API call. Anything else is resolved by an exact
        name match, failing loudly on an ambiguous or unresolvable name, the
        same way get_resource() does for a module's own identity.

        (A group literally named like a UUID would be treated as a pk here
        rather than looked up by name - a deliberately accepted edge case.)
        """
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

            response = self.client.core.core_groups_list(name=value)

            if len(response.results) == 1:
                resolved.append(str(response.results[0].pk))
                continue

            if len(response.results) > 1:
                self.fail(
                    f"Multiple groups found named '{value}' - use its UUID instead."
                )

            self.fail(
                f"No group found named '{value}', and it is not a valid UUID either."
            )

        return resolved
