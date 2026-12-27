import pytest
from authentik_client import CoreApi


@pytest.fixture
def api_class():
    return CoreApi
