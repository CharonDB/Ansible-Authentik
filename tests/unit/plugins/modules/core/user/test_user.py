from typing import ClassVar
from unittest.mock import call
from uuid import UUID

import pytest

from plugins.modules.core import user
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import (
    ModuleInitializationMixin,
    ResourceCheckModeMixin,
    ResourceCreateMixin,
    ResourceDeleteMixin,
    ResourceErrorMixin,
    ResourceListLookupMixin,
    ResourceUpdateMixin,
)

USERNAME = "alice"
GROUP_ID = "00000000-0000-4000-8000-000000000002"


class UserConfig(BaseModuleTests):
    MODULE = user
    RESOURCE_KEY = "user"

    LOOKUP_OPERATION: ClassVar[str] = "core_users_list"
    CREATE_OPERATION: ClassVar[str] = "core_users_create"
    UPDATE_OPERATION: ClassVar[str] = "core_users_partial_update"
    DELETE_OPERATION: ClassVar[str] = "core_users_destroy"

    ## Required parameters: what must be provided (AKA: PK)?
    REQUIRED_PARAMETERS: ClassVar[dict] = {
        "username": USERNAME,
    }

    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "name": "Alice",
        "is_active": False,
        "email": "alice@example.com",
        "attributes": {"key": "value"},
        "groups": [GROUP_ID],
        "path": "users",
        "type": "internal",
    }

    ## Matching Parameters: what does the user currently look like?
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "name": "Test Resource",
        "is_active": True,
        "email": "test@example.com",
        "attributes": {},
        "groups": ["00000000-0000-4000-8000-000000000001"],
        "path": "test_path",
        "type": "internal",
    }

    ## Update Parameters: what changes can/should be applied to the resource?
    UPDATE_PARAMETERS: ClassVar[dict] = {
        **OPTIONAL_PARAMETERS,
        "type": "external",
    }

    INVALID_PARAMETERS: ClassVar[dict] = {
        "type": ("unknown", ("type", "internal", "external", "unknown")),
        "password": ("placeholder", ("Unsupported parameters", "password")),
    }


class TestUserInitialization(UserConfig, ModuleInitializationMixin):
    pass


class TestUserCreate(UserConfig, ResourceCreateMixin):
    pass


class TestUserUpdate(UserConfig, ResourceUpdateMixin):
    pass


class TestUserDelete(UserConfig, ResourceDeleteMixin):
    pass


class TestUserErrors(UserConfig, ResourceErrorMixin):
    pass


class TestUserLookup(UserConfig, ResourceListLookupMixin):
    pass


class TestUserGroups(UserConfig):
    @pytest.mark.parametrize("matches", [0, 2], ids=["missing", "ambiguous"])
    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    def test_unresolvable_group_stops_without_mutation(
        self,
        run_module,
        resource_response,
        mock_response,
        lookup_call,
        lookup_operation,
        matches,
        exists,
    ):
        """Reject missing or ambiguous groups before creating or updating a user."""
        if not exists:
            mock_response(self.api, lookup_operation, variant="empty")
        groups = mock_response(self.api, "core_groups_list", variant=None if matches else "empty")
        if matches:
            groups.results[0].name = "staff"
            groups.results.append(groups.results[0].model_copy(update={"pk": UUID(GROUP_ID)}))

        result = run_module(expected_code=1, groups=["staff"])

        if matches:
            assert result["msg"] == "Multiple groups found named 'staff' - use its UUID instead."
        else:
            assert result["msg"] == (
                "No group found named 'staff', and it is not a valid UUID either."
            )
        assert self.api.mock_calls == [
            lookup_call,
            call.core_groups_list(name="staff"),
        ]

        self.client_class.return_value.close.assert_called_once_with()


class TestUserCheckMode(UserConfig, ResourceCheckModeMixin):
    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="Check-mode creation skips validation of named groups.",
    )
    def test_check_mode_create_fails_for_unknown_group(
        self, run_module, mock_response, missing_resource, lookup_call
    ):
        """Reject an unknown group during check-mode creation."""
        mock_response(self.api, "core_groups_list", variant="empty")

        result = run_module(expected_code=1, _ansible_check_mode=True, groups=["missing"])

        assert result["msg"] == (
            "No group found named 'missing', and it is not a valid UUID either."
        )
        assert self.api.mock_calls == [
            lookup_call,
            call.core_groups_list(name="missing"),
        ]
