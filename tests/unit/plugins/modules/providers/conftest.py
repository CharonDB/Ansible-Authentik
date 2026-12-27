import pytest
from authentik_client import ProvidersApi


@pytest.fixture
def api_class():
    return ProvidersApi
