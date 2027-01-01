import pytest
from authentik_client import PoliciesApi


@pytest.fixture
def api_class():
    return PoliciesApi
