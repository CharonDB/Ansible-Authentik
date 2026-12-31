from typing import ClassVar

import pytest
from authentik_client import UsageEnum

from plugins.modules.admin import file
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import ModuleInitializationMixin


class FileConfig(BaseModuleTests):
    MODULE = file
    RESOURCE_KEY = "file"

    LOOKUP_OPERATION = "admin_file_list"
    CREATE_OPERATION = "admin_file_create"
    DELETE_OPERATION = "admin_file_destroy"

    REQUIRED_PARAMETERS: ClassVar[dict] = {"name": "Branding/Logo.svg"}
    INVALID_PARAMETERS: ClassVar[dict] = {"usage": ("invalid", ("usage", "media", "invalid"))}


class TestFileInitialization(FileConfig, ModuleInitializationMixin):
    pass


class TestFileUpload(FileConfig):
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


class TestFileDelete(FileConfig):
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
        assert self.api.admin_file_list.call_args.kwargs["usage"] is UsageEnum.MEDIA
        assert self.api.admin_file_destroy.call_args.kwargs["usage"] is UsageEnum.MEDIA

        repeated = run_module(state="absent")
        assert repeated["changed"] is False
        assert self.api.mock_calls == [lookup_call, delete_call, lookup_call]


class TestFileCheckMode(FileConfig):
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


class TestFileValidation(FileConfig):
    @pytest.mark.parametrize("name", [None, "", "  \t "], ids=["missing", "empty", "whitespace"])
    def test_invalid_name_stops_before_lookup(self, run_module, name):
        result = run_module(name=name, expected_code=1)
        if name is None:
            assert "missing required arguments: name" in result["msg"]
            self.client_class.assert_not_called()
        else:
            assert result["msg"] == "name must contain a file name"
            self.client_class.return_value.close.assert_called_once_with()
        assert self.api.mock_calls == []

    @pytest.mark.parametrize("check_mode", [False, True], ids=["apply", "check"])
    @pytest.mark.parametrize("kind", ["omitted", "missing", "directory"])
    def test_upload_requires_local_file(
        self, run_module, missing_resource, tmp_path, lookup_call, kind, check_mode
    ):
        paths = {
            "omitted": None,
            "missing": str(tmp_path / "missing.svg"),
            "directory": str(tmp_path),
        }
        result = run_module(src=paths[kind], _ansible_check_mode=check_mode, expected_code=1)
        assert result["msg"] == "src must point to a local file when uploading a new file"
        assert self.api.mock_calls == [lookup_call]
        self.client_class.return_value.close.assert_called_once_with()


class TestFileErrors(FileConfig):
    def test_lookup_failure_prevents_upload(self, run_module, source, lookup_call, mock_error):
        error = mock_error(self.api, self.LOOKUP_OPERATION, status=403, reason="Forbidden")
        result = run_module(src=source, expected_code=1)
        self._assert_failure(result, error, [lookup_call])

    def test_upload_failure_skips_metadata_lookup(
        self, run_module, missing_resource, source, lookup_call, create_call, mock_error
    ):
        error = mock_error(self.api, self.CREATE_OPERATION, status=403, reason="Forbidden")
        result = run_module(src=source, expected_code=1)
        self._assert_failure(result, error, [lookup_call, create_call])

    def test_metadata_lookup_failure_does_not_retry_upload(
        self, run_module, source, lookup_call, create_call, mock_error
    ):
        error = mock_error(self.api, self.LOOKUP_OPERATION, status=503, reason="Unavailable")
        self.api.admin_file_list.side_effect = [[], error]
        result = run_module(src=source, expected_code=1)
        self._assert_failure(result, error, [lookup_call, create_call, lookup_call])

    def test_delete_failure_is_reported(
        self, run_module, existing_resource, lookup_call, delete_call, mock_error
    ):
        error = mock_error(self.api, self.DELETE_OPERATION, status=404, reason="Not Found")
        result = run_module(state="absent", expected_code=1)
        self._assert_failure(result, error, [lookup_call, delete_call])

    def _assert_failure(self, result, error, expected_calls):
        assert result["msg"] == f"Unexpected error: {error}"
        assert self.RESOURCE_KEY not in result
        assert self.api.mock_calls == expected_calls
        self.client_class.return_value.close.assert_called_once_with()
