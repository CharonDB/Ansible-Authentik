import json
from typing import ClassVar
from unittest.mock import Mock

import pytest

from plugins.modules.admin import settings
from tests.unit.base import BaseModuleTests
from tests.unit.plugins.modules.mixin import ModuleInitializationMixin


class SettingsConfig(BaseModuleTests):
    MODULE = settings
    RESOURCE_KEY = "settings"
    REQUIRED_PARAMETERS: ClassVar[dict] = {}
    INVALID_PARAMETERS: ClassVar[dict] = {
        "impersonation": ("invalid", ("impersonation", "bool")),
        "default_token_length": ("invalid", ("default_token_length", "int")),
        "flags": ({"unknown": True}, ("flags", "unknown")),
    }
    UPDATE_PARAMETERS: ClassVar[dict] = {
        "avatars": "gravatar",
        "default_user_change_name": False,
        "default_user_change_email": False,
        "default_user_change_username": False,
        "event_retention": "days=60",
        "reputation_lower_limit": 0,
        "reputation_upper_limit": 0,
        "footer_links": [],
        "gdpr_compliance": True,
        "impersonation": False,
        "impersonation_require_reason": True,
        "default_token_duration": "hours=4",
        "default_token_length": 80,
        "pagination_default_page_size": 50,
        "pagination_max_page_size": 200,
    }

    @staticmethod
    def _assert_requests(transport, *requests):
        assert transport.call_count == len(requests)
        for actual, (method, body) in zip(transport.call_args_list, requests, strict=True):
            verb, url, headers, payload, _ = actual.args
            assert verb == method
            assert url == "https://authentik.example.invalid/api/v3/admin/settings/"
            assert headers["Accept"] == "application/json"
            assert headers["Authorization"] == "Bearer unit-test-token"
            if body is not None:
                assert headers["Content-Type"] == "application/json"
            assert payload == body


class TestSettingsInitialization(SettingsConfig, ModuleInitializationMixin):
    pass


class TestSettingsValidation(SettingsConfig):
    def test_invalid_state(self, run_module, transport):
        """Tenant settings have no absent state."""
        result = run_module(state="absent", expected_code=1)
        assert "Unsupported parameters" in result["msg"]
        assert "state" in result["msg"]
        self.client_class.assert_not_called()
        transport.assert_not_called()


class TestSettingsRead(SettingsConfig):
    @pytest.mark.parametrize("check_mode", [False, True])
    def test_read_only(self, run_module, transport, current_settings, check_mode):
        result = run_module(_ansible_check_mode=check_mode)
        assert result["changed"] is False
        assert result["settings"] == current_settings
        self._assert_requests(transport, ("GET", None))


class TestSettingsUpdate(SettingsConfig):
    def test_partial_update_and_repeat(
        self, run_module, transport, current_settings, update_parameter
    ):
        preview = run_module(_ansible_check_mode=True, **update_parameter)
        assert preview["changed"] is True
        assert preview["settings"] == current_settings
        self._assert_requests(transport, ("GET", None))

        updated = run_module(**update_parameter)
        assert updated["changed"] is True
        assert updated["settings"] == current_settings | update_parameter
        repeated = run_module(**update_parameter)
        assert repeated["changed"] is False
        assert repeated["settings"] == updated["settings"]
        self._assert_requests(
            transport, ("GET", None), ("GET", None), ("PATCH", update_parameter), ("GET", None)
        )

    @pytest.mark.parametrize(
        "flag",
        [
            "enterprise_audit_include_expanded_diff",
            "policies_buffered_access_view",
            "flows_continuous_login",
            "flows_refresh_others",
        ],
    )
    def test_patch_preserves_unmanaged_flags(self, run_module, current_settings, transport, flag):
        options = {"flags": {flag: False}, "impersonation": False, "avatars": "initials"}
        patch = {"flags": current_settings["flags"] | {flag: False}, "impersonation": False}

        preview = run_module(_ansible_check_mode=True, **options)
        assert preview["changed"] is True
        assert preview["settings"] == current_settings

        result = run_module(**options)
        assert result["changed"] is True
        assert result["settings"] == current_settings | patch
        assert run_module(**options)["changed"] is False
        self._assert_requests(
            transport, ("GET", None), ("GET", None), ("PATCH", patch), ("GET", None)
        )

    @pytest.mark.parametrize("flags", [{}, {"flows_refresh_others": True}])
    @pytest.mark.parametrize("check_mode", [False, True])
    def test_matching_flags_skip_patch(
        self, run_module, current_settings, transport, flags, check_mode
    ):
        result = run_module(flags=flags, _ansible_check_mode=check_mode)
        assert result["changed"] is False
        assert result["settings"] == current_settings
        self._assert_requests(transport, ("GET", None))


class TestSettingsErrors(SettingsConfig):
    @pytest.mark.parametrize(
        ("method", "status", "reason"),
        [("GET", 403, "Forbidden"), ("PATCH", 400, "Bad Request"), ("PATCH", 503, "Unavailable")],
    )
    def test_api_failure(self, run_module, transport, current_settings, method, status, reason):
        failure = Mock(status=status, reason=reason, headers={})
        failure.read.return_value = b'{"detail":"Settings request failed"}'
        options = {"impersonation": False}
        expected = [("GET", None)]
        if method == "PATCH":
            current = Mock(status=200)
            current.read.return_value = json.dumps(current_settings).encode()
            transport.side_effect = [current, failure]
            expected.append(("PATCH", options))
        else:
            transport.side_effect = [failure]

        result = run_module(expected_code=1, **options)
        assert str(status) in result["msg"]
        assert reason in result["msg"]
        assert "Settings request failed" in result["msg"]
        assert "settings" not in result
        self._assert_requests(transport, *expected)
        self.client_class.return_value.close.assert_called_once_with()
