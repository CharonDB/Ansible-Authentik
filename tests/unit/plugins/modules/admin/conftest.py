import pytest
from authentik_client import AdminApi


@pytest.fixture
def api_class():
    return AdminApi
