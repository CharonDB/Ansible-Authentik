import json
from pathlib import Path
from unittest.mock import create_autospec

import authentik_client
import pytest
from authentik_client.exceptions import ApiException

ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures"
REGISTRY = ROOT / "response_registry.json"


@pytest.fixture(scope="session")
def response_registry():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


@pytest.fixture
def load_response(response_registry):

    def loader(operation, status=200, model=None, variant=None):

        filename = f"{status}_{variant}.json" if variant else f"{status}.json"

        path = FIXTURES / operation / filename

        if not path.is_file():
            raise FileNotFoundError(f"Fixture not found: {path}")

        data = json.loads(path.read_text(encoding="utf-8"))

        if data is None:
            return None

        # Explicit model override.
        if model is not None:
            return model.from_dict(data)

        # Automatically resolve the response model.
        definition = response_registry.get(operation, {}).get(str(status))

        if not definition:
            return data

        model_class = getattr(
            authentik_client,
            definition["model"],
        )

        if definition["array"]:
            return [model_class.from_dict(item) for item in data]

        return model_class.from_dict(data)

    return loader


@pytest.fixture
def mock_api():

    def factory(api_class):
        return create_autospec(
            api_class,
            instance=True,
            spec_set=True,
        )

    return factory


@pytest.fixture
def mock_response(load_response):

    def factory(
        api,
        operation,
        status=200,
        model=None,
        variant=None,
    ):
        response = load_response(
            operation,
            status=status,
            model=model,
            variant=variant,
        )

        getattr(api, operation).return_value = response

        return response

    return factory


@pytest.fixture
def mock_error():

    def factory(api, operation, status=500, reason=None):

        exception = ApiException(
            status=status,
            reason=reason or "Mocked API error",
        )

        getattr(api, operation).side_effect = exception

        return exception

    return factory
