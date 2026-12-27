from typing import ClassVar

import pytest

from plugins.modules.admin import file
from tests.unit.base import BaseModuleTests
from tests.unit.mixin import ModuleInitializationMixin


class TestFile(BaseModuleTests, ModuleInitializationMixin):
    MODULE = file
    RESOURCE_KEY = "file"

    LOOKUP_OPERATION = "admin_file_list"
    CREATE_OPERATION = "admin_file_create"
    DELETE_OPERATION = "admin_file_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"name": "Branding/Logo.svg"}
    INVALID_PARAMETERS: ClassVar[dict] = {"usage": ("invalid", ("usage", "media", "invalid"))}

    def test_upload_and_repeat(
        self, run_module, existing_resource, source, lookup_call, create_call
    ):
        # The first lookup misses. The post-upload lookup and repeat see the stored file.
        self.api.admin_file_list.side_effect = [[], [existing_resource], [existing_resource]]
        result = run_module(src=source)
        assert result["changed"] is True
        assert result["file"]["name"] == existing_resource.name
        assert result["file"]["mime_type"] == "image/svg+xml"
        assert result["file"]["url"] == existing_resource.url
        assert self.api.mock_calls == [lookup_call, create_call, lookup_call]

        repeated = run_module()
        assert repeated["changed"] is False
        assert repeated["file"] == result["file"]
        assert self.api.mock_calls == [lookup_call, create_call, lookup_call, lookup_call]

    def test_existing_file_is_kept(self, run_module, existing_resource, source, lookup_call):
        result = run_module(src=source, usage="media")
        assert result["changed"] is False
        assert result["file"]["name"] == existing_resource.name
        assert self.api.mock_calls == [lookup_call]

    def test_delete_exact_match_and_repeat(
        self, run_module, existing_resource, lookup_call, delete_call
    ):
        similar = [
            existing_resource.model_copy(update={"name": name})
            for name in ("branding/logo.svg", "Branding/Logo.svg.bak")
        ]
        self.api.admin_file_list.side_effect = [[*similar, existing_resource], similar]
        result = run_module(name="  Branding/Logo.svg  ", state="absent")
        assert result["changed"] is True
        assert "file" not in result
        assert self.api.mock_calls == [lookup_call, delete_call]

        repeated = run_module(state="absent")
        assert repeated["changed"] is False
        assert self.api.mock_calls == [lookup_call, delete_call, lookup_call]

    @pytest.mark.parametrize(
        ("exists", "state", "changed"),
        [
            pytest.param(False, "present", True, id="upload"),
            pytest.param(True, "present", False, id="already-present"),
            pytest.param(True, "absent", True, id="delete"),
            pytest.param(False, "absent", False, id="already-absent"),
        ],
    )
    def test_check_mode(self, request, run_module, source, lookup_call, exists, state, changed):
        current = request.getfixturevalue("existing_resource" if exists else "missing_resource")
        options = {"src": source} if not exists and state == "present" else {}
        result = run_module(_ansible_check_mode=True, state=state, **options)
        assert result["changed"] is changed
        if exists and state == "present":
            assert result["file"]["name"] == current.name
        else:
            assert "file" not in result
        assert self.api.mock_calls == [lookup_call]
