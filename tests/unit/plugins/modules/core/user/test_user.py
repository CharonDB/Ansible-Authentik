from typing import ClassVar
from unittest.mock import call
from uuid import UUID

import pytest

from tests.unit.base import BaseModuleTests
from tests.unit.mixin import (
    ModuleInitializationMixin,
    ResourceCheckModeMixin,
    ResourceCreateMixin,
    ResourceDeleteMixin,
    ResourceErrorMixin,
    ResourceUpdateMixin,
)

USERNAME = "alice"
GROUP_ID = "00000000-0000-4000-8000-000000000002"


class TestUser(
    BaseModuleTests,
    ModuleInitializationMixin,
    ResourceCreateMixin,
    ResourceUpdateMixin,
    ResourceDeleteMixin,
    ResourceCheckModeMixin,
    ResourceErrorMixin,
):
    ## Required parameters: what must be provided (AKA: PK)?
    REQUIRED_PARAMETERS: ClassVar[dict] = {
        "username": USERNAME,
    }

    OPTIONAL_PARAMETERS: ClassVar[dict] = {
        "name": "Alice",
        "is_active": False,
        "email": "alice@example.com",
        "attributes": {"key": "value"},
        "groups": [GROUP_ID],
        "path": "users",
        "type": "internal",
    }

    ## Matching Parameters: what does the user currently look like?
    MATCHING_PARAMETERS: ClassVar[dict] = {
        "name": "Test Resource",
        "is_active": True,
        "email": "test@example.com",
        "attributes": {},
        "groups": ["00000000-0000-4000-8000-000000000001"],
        "path": "test_path",
        "type": "internal",
    }

    ## Update Parameters: what changes can/should be applied to the resource?
    UPDATE_PARAMETERS: ClassVar[dict] = {
        **OPTIONAL_PARAMETERS,
        "type": "external",
    }

    INVALID_PARAMETERS: ClassVar[dict] = {
        "type": ("unknown", ("type", "internal", "external", "unknown")),
        "password": ("placeholder", ("Unsupported parameters", "password")),
    }

