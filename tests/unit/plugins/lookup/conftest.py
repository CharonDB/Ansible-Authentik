from unittest.mock import Mock

import pytest

from plugins.module_utils import authentik_lookup_module


@pytest.fixture
def client_factory(monkeypatch):
    factory = Mock()
    monkeypatch.setattr(authentik_lookup_module, "AuthentikClient", factory)
    return factory
