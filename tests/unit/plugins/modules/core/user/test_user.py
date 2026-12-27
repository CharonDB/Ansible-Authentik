#import pytest
from tests.unit.base import BaseModuleTests
from tests.unit.mixin import ModuleInitializationMixin, ResourceCreateMixin, ResourceUpdateMixin, ResourceDeleteMixin

USERNAME = "alice"
GROUP_ID = "00000000-0000-4000-8000-000000000002"


class TestUser(BaseModuleTests, ModuleInitializationMixin, ResourceCreateMixin, ResourceUpdateMixin, ResourceDeleteMixin):

    REQUIRED_PARAMETERS = {
        "username": USERNAME,
    }
    
    OPTIONAL_PARAMETERS = {
        "name": "Alice",
        "is_active": False,
        "email": "alice@example.com",
        "attributes": {"key": "value"},
        "groups": [GROUP_ID],
        "path": "users",
        "type": "internal",
    }

    UPDATE_PARAMETERS = {
        **OPTIONAL_PARAMETERS,
        "type": "external",
    }
