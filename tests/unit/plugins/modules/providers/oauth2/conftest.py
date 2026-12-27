import json
from unittest.mock import Mock, call

import pytest
from authentik_client import FlowsApi, OAuth2ProviderRequest, PatchedOAuth2ProviderRequest


@pytest.fixture
def ambiguous_resource(resource_response):
    current = resource_response.results[0]
    resource_response.results.append(current.model_copy(update={"pk": current.pk + 1}))


@pytest.fixture
def ambiguous_resource_message(required_parameters):
    return f"Multiple OAuth2 providers found with name '{required_parameters['name']}'"


@pytest.fixture
def delete_parameters(resource_response):
    return {"id": resource_response.results[0].pk}


@pytest.fixture
def expected_check_mode_resource(resource_response):
    current = resource_response.results[0]
    return {"pk": current.pk, "client_id": current.client_id, "name": current.name}


@pytest.fixture
def create_call(create_parameters):
    return call.providers_oauth2_create(
        o_auth2_provider_request=OAuth2ProviderRequest(**create_parameters, redirect_uris=[])
    )


@pytest.fixture
def update_call(resource_response, update_parameters):
    return call.providers_oauth2_partial_update(
        id=resource_response.results[0].pk,
        patched_o_auth2_provider_request=PatchedOAuth2ProviderRequest(**update_parameters),
    )


@pytest.fixture
def persist_update(resource_response, update_method):
    def apply_update(*, id, patched_o_auth2_provider_request):
        current = resource_response.results[0]
        assert id == current.pk
        changes = patched_o_auth2_provider_request.model_dump(exclude_unset=True)
        updated = type(current).model_validate({**current.model_dump(), **changes})
        resource_response.results[0] = updated
        return updated

    update_method.side_effect = apply_update


@pytest.fixture
def flows(monkeypatch, mock_api):
    api = mock_api(FlowsApi)
    monkeypatch.setattr("authentik_client.FlowsApi", Mock(return_value=api))
    return api


@pytest.fixture
def assert_private(monkeypatch, caplog):
    """Check returned JSON and both forms of Ansible's invocation log."""
    log = Mock()
    monkeypatch.setattr("ansible.module_utils.basic.AnsibleModule.log", log)

    def check(result, *secrets):
        assert log.called
        output = json.dumps(result) + str(log.call_args_list) + caplog.text
        if any(secret in output for secret in secrets):
            pytest.fail("A synthetic client secret appeared in module output or logs")
        if "provider" in result:
            assert result["provider"]["client_secret"] == "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"

    return check
