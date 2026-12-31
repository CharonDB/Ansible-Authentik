from typing import ClassVar
from unittest.mock import call
from uuid import UUID

import pytest

from plugins.modules.core import group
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

PARENT_ID = "00000000-0000-4000-8000-000000000001"


class GroupConfig(BaseModuleTests):
    MODULE = group
    RESOURCE_KEY = "group"

    LOOKUP_OPERATION: ClassVar[str] = "core_groups_list"
    CREATE_OPERATION: ClassVar[str] = "core_groups_create"
    UPDATE_OPERATION: ClassVar[str] = "core_groups_partial_update"
    DELETE_OPERATION: ClassVar[str] = "core_groups_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"name": "engineering"}
    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "is_superuser": True,
        "parents": ["00000000-0000-4000-8000-000000000002"],
        "users": [42],
        "attributes": {"department": "engineering"},
        "roles": ["00000000-0000-4000-8000-000000000005"],
    }
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "is_superuser": False,
        "parents": [PARENT_ID],
        "users": [1],
        "attributes": {},
        "roles": ["00000000-0000-4000-8000-000000000001"],
    }
    UPDATE_PARAMETERS: ClassVar[dict] = {**OPTIONAL_PARAMETERS}
    INVALID_PARAMETERS: ClassVar[dict] = {
        "users": (["alice"], ("users", "int")),
        "members": ([42], ("Unsupported parameters", "members")),
    }


class TestGroupInitialization(GroupConfig, ModuleInitializationMixin):
    pass


class TestGroupCreate(GroupConfig, ResourceCreateMixin):
    pass


class TestGroupDelete(GroupConfig, ResourceDeleteMixin):
    pass


class TestGroupErrors(GroupConfig, ResourceErrorMixin):
    pass


class TestGroupLookup(GroupConfig, ResourceListLookupMixin):
    pass


class TestGroupParents(GroupConfig):
    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    @pytest.mark.parametrize("matches", [0, 2], ids=["missing", "ambiguous"])
    def test_unresolvable_parent_stops_without_mutation(
        self, run_module, resource_response, load_response, lookup_call, matches, exists
    ):
        current = (
            resource_response if exists else load_response("core_groups_list", variant="empty")
        )
        parents = load_response("core_groups_list", variant=None if matches else "empty")
        if matches:
            parents.results[0].name = "staff"
            parents.results.append(
                parents.results[0].model_copy(
                    update={"pk": UUID(self.OPTIONAL_PARAMETERS["parents"][0])}
                )
            )
        self.api.core_groups_list.side_effect = [current, parents]

        result = run_module(expected_code=1, parents=["staff"])

        if matches:
            assert result["msg"] == "Multiple groups found named 'staff' - use its UUID instead."
        else:
            assert (
                result["msg"] == "No group found named 'staff', and it is not a valid UUID either."
            )
        assert self.api.mock_calls == [lookup_call, call.core_groups_list(name="staff")]
        self.client_class.return_value.close.assert_called_once_with()

    def test_matching_parent_name_is_idempotent(
        self, run_module, resource_response, load_response, lookup_call
    ):
        parents = load_response("core_groups_list")
        parents.results[0].name = "staff"
        self.api.core_groups_list.side_effect = [resource_response, parents]

        result = run_module(parents=["staff"])

        assert result["changed"] is False
        assert self.api.mock_calls == [lookup_call, call.core_groups_list(name="staff")]

    @pytest.mark.parametrize("exists", [False, True], ids=["create", "update"])
    def test_named_parent_is_sent_as_uuid(
        self, request, run_module, load_response, create_method, update_method, exists
    ):
        request.getfixturevalue("existing_resource" if exists else "missing_resource")
        lookup = self.api.core_groups_list
        parents = load_response("core_groups_list")
        parent_id = UUID(self.OPTIONAL_PARAMETERS["parents"][0])
        parents.results[0].name = "staff"
        parents.results[0].pk = parent_id
        lookup.side_effect = [lookup.return_value, parents]

        result = run_module(parents=["staff"])

        assert result["changed"] is True
        assert lookup.call_args_list == [call(**self.REQUIRED_PARAMETERS), call(name="staff")]
        if exists:
            update_method.assert_called_once()
            payload = update_method.call_args.kwargs["patched_group_request"]
        else:
            create_method.assert_called_once()
            payload = create_method.call_args.kwargs["group_request"]
        assert payload.model_dump(mode="json")["parents"] == [str(parent_id)]


class TestGroupUpdate(GroupConfig, ResourceUpdateMixin):
    def test_clear_memberships(self, run_module, existing_resource, persist_update, update_method):
        options = {"users": [], "parents": [], "roles": []}
        self._assert_update(run_module, update_method, options, options)
        assert run_module(**options)["changed"] is False
        update_method.assert_called_once()


class TestGroupCheckMode(GroupConfig, ResourceCheckModeMixin):
    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="Check-mode creation skips validation of named parents.",
    )
    def test_check_mode_create_fails_for_unknown_parent(
        self, run_module, missing_resource, load_response, lookup_call
    ):
        lookup = self.api.core_groups_list
        lookup.side_effect = [
            lookup.return_value,
            load_response("core_groups_list", variant="empty"),
        ]

        result = run_module(expected_code=1, _ansible_check_mode=True, parents=["missing"])

        assert result["msg"] == "No group found named 'missing', and it is not a valid UUID either."
        assert self.api.mock_calls == [lookup_call, call.core_groups_list(name="missing")]
