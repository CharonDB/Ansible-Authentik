from unittest.mock import call

import pytest


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "source.svg"
    path.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
    return str(path)


@pytest.fixture
def existing_resource(resource_response, required_parameters):
    current = resource_response[0]
    current.name = required_parameters["name"]
    current.mime_type = "image/svg+xml"
    current.url = f"https://media.example.invalid/{current.name}"
    return current


@pytest.fixture
def missing_resource(sdk, mock_response, lookup_operation):
    api, _ = sdk
    mock_response(api, lookup_operation, variant="empty")


@pytest.fixture
def lookup_call():
    return call.admin_file_list(manageable_only=True, search="branding/logo.svg", usage="media")


@pytest.fixture
def create_call(source, required_parameters):
    return call.admin_file_create(file=source, **required_parameters, usage="media")


@pytest.fixture
def delete_parameters(required_parameters):
    return {**required_parameters, "usage": "media"}
