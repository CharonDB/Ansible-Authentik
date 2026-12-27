import json
from unittest.mock import Mock

import pytest
from authentik_client import ApiClient


@pytest.fixture
def current_settings():
    # The raw endpoint supports sparse flags, including keys unknown to the module.
    return {
        "avatars": "initials",
        "default_user_change_name": True,
        "default_user_change_email": True,
        "default_user_change_username": True,
        "event_retention": "days=30",
        "reputation_lower_limit": -10,
        "reputation_upper_limit": 10,
        "footer_links": [{"name": "Help", "href": "https://example.invalid/help"}],
        "gdpr_compliance": False,
        "impersonation": True,
        "impersonation_require_reason": False,
        "default_token_duration": "hours=2",
        "default_token_length": 60,
        "pagination_default_page_size": 20,
        "pagination_max_page_size": 100,
        "flags": {"flows_refresh_others": True, "other_flag": True},
    }


@pytest.fixture(autouse=True)
def transport(sdk, monkeypatch, current_settings):
    """Use real SDK serialization and simulate the tenant at the HTTP boundary."""
    stored = current_settings.copy()

    def respond(method, url, headers, body, post_params):
        if method == "PATCH":
            stored.update(body)
        response = Mock(status=200)
        response.read.return_value = json.dumps(stored).encode()
        return response

    send = Mock(side_effect=respond)
    monkeypatch.setattr("authentik_client.ApiClient", ApiClient)
    monkeypatch.setattr(ApiClient, "call_api", send)
    return send


@pytest.fixture
def existing_resource(current_settings):
    return current_settings
