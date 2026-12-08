import json
from unittest.mock import create_autospec
from uuid import UUID

import pytest
from ansible.module_utils import basic
from authentik_client import ProvidersApi, OAuth2ProviderRequest

from plugins.module_utils import authentik_base_module as base

# Use absolute import to avoid confusion with the test directory named oauth2
from pathlib import Path
import importlib.util

# Navigate from conftest.py to the oauth2.py module
# conftest is at: tests/unit/plugins/modules/providers/oauth2/conftest.py
# oauth2 is at: plugins/modules/providers/oauth2.py
conftest_dir = Path(__file__).parent  # tests/unit/plugins/modules/providers/oauth2
repo_root = conftest_dir.parent.parent.parent.parent.parent.parent  # repo root
oauth2_path = repo_root / "plugins" / "modules" / "providers" / "oauth2.py"

spec = importlib.util.spec_from_file_location("oauth2_module", str(oauth2_path))
oauth2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oauth2)

PROVIDER_NAME = "test-oauth2"
SERVER_URL = "https://authentik.example.invalid/api/v3"
AUTHORIZATION_FLOW_UUID = "00000000-0000-4000-8000-000000000001"
AUTHENTICATION_FLOW_UUID = "00000000-0000-4000-8000-000000000002"
INVALIDATION_FLOW_UUID = "00000000-0000-4000-8000-000000000003"


@pytest.fixture
def run_oauth2(monkeypatch, capsys, providers_sdk):
    # providers_sdk replaces the Authentik client; isolate arguments from the environment.
    monkeypatch.delenv("AUTHENTIK_SERVER_URL", raising=False)
    monkeypatch.delenv("AUTHENTIK_API_TOKEN", raising=False)

    def run(*, expected_code=0, **overrides):
        # Overrides replace defaults; None omits an argument for validation tests.
        args = {
            "server_url": SERVER_URL,
            "api_token": "unit-test-token",
            "name": PROVIDER_NAME,
            "authorization_flow": AUTHORIZATION_FLOW_UUID,
            "invalidation_flow": INVALIDATION_FLOW_UUID,
            **overrides,
        }
        args = {key: value for key, value in args.items() if value is not None}
        # Let Ansible validate arguments, redact secrets, and terminate normally.
        monkeypatch.setattr(
            basic, "_ANSIBLE_ARGS", json.dumps({"ANSIBLE_MODULE_ARGS": args}).encode()
        )
        monkeypatch.setattr(basic, "_ANSIBLE_PROFILE", "legacy")
        
        # Ansible exits after writing JSON; check the exit code and parse its result.
        with pytest.raises(SystemExit) as termination:
            oauth2.main()
        assert termination.value.code == expected_code
        result = json.loads(capsys.readouterr().out)
        assert result.get("failed", False) is bool(expected_code)
        return result

    return run


@pytest.fixture
def oauth2_providers(providers_sdk, mock_response):
    api, flows_api, _ = providers_sdk
    listing = mock_response(api, "providers_oauth2_list")
    listing.results[0].name = PROVIDER_NAME
    listing.results[0].pk = 99
    listing.results[0].client_id = "test-client-id"
    listing.results[0].client_type = "confidential"
    listing.results[0].authorization_flow = UUID(AUTHORIZATION_FLOW_UUID)
    listing.results[0].invalidation_flow = UUID(INVALIDATION_FLOW_UUID)
    listing.results[0].redirect_uris = []
    return listing


@pytest.fixture
def flows(providers_sdk, mock_response):
    api, flows_api, _ = providers_sdk
    # Mock authorization flow
    auth_flow = mock_response(flows_api, "flows_instances_list")
    auth_flow.results[0].slug = "default-authorization-flow"
    auth_flow.results[0].pk = UUID(AUTHORIZATION_FLOW_UUID)
    
    # Mock authentication flow
    authn_flow = mock_response(flows_api, "flows_instances_list")
    authn_flow.results[0].slug = "default-authentication-flow"
    authn_flow.results[0].pk = UUID(AUTHENTICATION_FLOW_UUID)
    
    # Mock invalidation flow
    invalid_flow = mock_response(flows_api, "flows_instances_list")
    invalid_flow.results[0].slug = "default-invalidation-flow"
    invalid_flow.results[0].pk = UUID(INVALIDATION_FLOW_UUID)
    
    return {
        "authorization": auth_flow,
        "authentication": authn_flow,
        "invalidation": invalid_flow,
    }
