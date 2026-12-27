from unittest.mock import Mock, call

import pytest
from authentik_client import ApplicationRequest, PatchedApplicationRequest, ProvidersApi


@pytest.fixture
def missing_resource(sdk, lookup_operation, mock_response, create_operation):
    api, _ = sdk
    getattr(api, lookup_operation).return_value = None
    mock_response(api, create_operation, status=201)


@pytest.fixture
def delete_parameters(required_parameters):
    return required_parameters


@pytest.fixture
def expected_check_mode_resource(resource_response):
    return {"slug": resource_response.slug, "name": resource_response.name}


@pytest.fixture
def create_call(create_parameters):
    return call.core_applications_create(
        application_request=ApplicationRequest(**create_parameters)
    )


@pytest.fixture
def update_call(required_parameters, update_parameters):
    return call.core_applications_partial_update(
        **required_parameters,
        patched_application_request=PatchedApplicationRequest(**update_parameters),
    )


@pytest.fixture
def persist_update(resource_response, update_method):
    def apply_update(*, slug, patched_application_request):
        assert slug == resource_response.slug
        for key, value in patched_application_request.model_dump(exclude_unset=True).items():
            setattr(resource_response, key, value)
        return resource_response

    update_method.side_effect = apply_update


@pytest.fixture
def providers(monkeypatch, mock_api):
    api = mock_api(ProvidersApi)
    monkeypatch.setattr("authentik_client.ProvidersApi", Mock(return_value=api))
    return api
