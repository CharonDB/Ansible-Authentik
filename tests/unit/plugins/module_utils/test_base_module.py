import json
from unittest.mock import MagicMock

import pytest
from ansible.module_utils import basic
from ansible.module_utils.common.text.converters import to_bytes

from plugins.module_utils.authentik_base_module import AuthentikBaseModule
from plugins.module_utils.authentik_client import AuthentikClientError
from plugins.module_utils.authentik_group_utils import GroupReferenceError


def set_module_args(args):
    """Feed `args` to the next AnsibleModule() construction (standard
    ansible-collection unit-test pattern). ansible-core requires both the
    serialized args and a serialization profile to be set - "legacy" is the
    same profile _debugging.load_params() defaults to for direct invocation."""
    serialized = json.dumps({"ANSIBLE_MODULE_ARGS": args})
    basic._ANSIBLE_ARGS = to_bytes(serialized)
    basic._ANSIBLE_PROFILE = "legacy"


def _base_args(**overrides):
    args = {
        "name": "alice",
        "server_url": "https://authentik.example.com/api/v3",
        "state": "present",
    }
    args.update(overrides)
    return args


class AnsibleExitJson(Exception):
    """Raised in place of AnsibleModule.exit_json() so tests can inspect the result."""


class AnsibleFailJson(Exception):
    """Raised in place of AnsibleModule.fail_json() so tests can inspect the failure."""


def _exit_json(*args, **kwargs):
    raise AnsibleExitJson(kwargs)


def _fail_json(*args, **kwargs):
    kwargs.setdefault("failed", True)
    raise AnsibleFailJson(kwargs)


@pytest.fixture(autouse=True)
def patch_ansible_module(monkeypatch):
    monkeypatch.setattr(basic.AnsibleModule, "exit_json", _exit_json)
    monkeypatch.setattr(basic.AnsibleModule, "fail_json", _fail_json)


@pytest.fixture(autouse=True)
def patch_authentik_client(monkeypatch):
    """Never build a real AuthentikClient / attempt a network connection."""
    monkeypatch.setattr("plugins.module_utils.authentik_base_module.HAS_AUTHENTIK_CLIENT", True)
    monkeypatch.setattr(
        "plugins.module_utils.authentik_base_module.AuthentikClient",
        MagicMock(return_value=MagicMock()),
    )


class DummyModule(AuthentikBaseModule):
    """A minimal concrete module used to exercise AuthentikBaseModule's flow.

    `current_resource` and `recorder` are class attributes (not instance
    attributes) because __init__ runs the whole exec/exit flow synchronously
    and raises out of the constructor on success/failure - tests never get to
    hold a live instance, so state is configured/read on the class itself.
    """

    RESOURCE_NAME = "dummy"
    current_resource = None
    recorder = None

    def __init__(self):
        super().__init__(
            argument_spec={
                "name": {"type": "str", "required": True},
                # exec_module() reads params["state"] - every real subclass
                # (e.g. core.user) declares this itself, so the fixture must too.
                "state": {"type": "str", "choices": ["present", "absent"], "default": "present"},
            },
            supports_check_mode=True,
        )

    def get_resource(self):
        return self.current_resource

    def create_resource(self):
        self.recorder["create_resource"] = True
        return {"name": self.params["name"]}

    def update_resource(self, current, changes):
        self.recorder["update_resource"] = changes
        return {**current, **changes}

    def delete_resource(self, current):
        self.recorder["delete_resource"] = True

    def desired_state(self):
        return {"name": self.params["name"]}


@pytest.fixture(autouse=True)
def reset_dummy_module():
    DummyModule.current_resource = None
    DummyModule.recorder = {}
    yield
    DummyModule.current_resource = None
    DummyModule.recorder = {}


def test_create_when_absent():
    """Create a missing resource and return it as changed."""
    set_module_args(_base_args())
    DummyModule.current_resource = None

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert result["dummy"] == {"name": "alice"}
    assert DummyModule.recorder.get("create_resource") is True


def test_create_check_mode_makes_no_api_call():
    """Predict resource creation without calling the create method."""
    set_module_args(_base_args(_ansible_check_mode=True))
    DummyModule.current_resource = None

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert "create_resource" not in DummyModule.recorder


def test_noop_when_already_matches_desired_state():
    """Leave a resource unchanged when it already matches the desired state."""
    set_module_args(_base_args())
    DummyModule.current_resource = {"name": "alice"}

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is False
    assert "update_resource" not in DummyModule.recorder


def test_update_when_diff_exists():
    """Update an existing resource with only its differing fields."""
    set_module_args(_base_args())
    DummyModule.current_resource = {"name": "bob"}

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert DummyModule.recorder["update_resource"] == {"name": "alice"}


def test_update_check_mode_makes_no_api_call():
    """Predict a resource update without calling the update method."""
    set_module_args(_base_args(_ansible_check_mode=True))
    DummyModule.current_resource = {"name": "bob"}

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert "update_resource" not in DummyModule.recorder


def test_delete_when_absent_is_noop():
    """Leave a missing resource unchanged when the desired state is absent."""
    set_module_args(_base_args(state="absent"))
    DummyModule.current_resource = None

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is False
    assert "delete_resource" not in DummyModule.recorder


def test_delete_when_present():
    """Delete an existing resource when the desired state is absent."""
    set_module_args(_base_args(state="absent"))
    DummyModule.current_resource = {"name": "alice"}

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert DummyModule.recorder.get("delete_resource") is True


def test_delete_check_mode_makes_no_api_call():
    """Predict deletion without calling the delete method."""
    set_module_args(_base_args(state="absent", _ansible_check_mode=True))
    DummyModule.current_resource = {"name": "alice"}

    with pytest.raises(AnsibleExitJson) as exc_info:
        DummyModule()

    result = exc_info.value.args[0]
    assert result["changed"] is True
    assert "delete_resource" not in DummyModule.recorder


def test_exception_in_get_resource_fails_cleanly(monkeypatch):
    """Return a failure containing an unexpected lookup exception."""

    def boom(self):
        raise RuntimeError("kaboom")

    monkeypatch.setattr(DummyModule, "get_resource", boom)
    set_module_args(_base_args())

    with pytest.raises(AnsibleFailJson) as exc_info:
        DummyModule()

    assert "kaboom" in exc_info.value.args[0]["msg"]


def test_authentik_client_error_fails_cleanly(monkeypatch):
    """Return the client configuration error as an Ansible failure."""

    def raise_error(*args, **kwargs):
        raise AuthentikClientError("bad config")

    monkeypatch.setattr("plugins.module_utils.authentik_base_module.AuthentikClient", raise_error)
    set_module_args(_base_args())

    with pytest.raises(AnsibleFailJson) as exc_info:
        DummyModule()

    assert exc_info.value.args[0]["msg"] == "bad config"


def test_group_reference_error_fails_cleanly(monkeypatch):
    """Return a group reference error as an Ansible failure."""

    def raise_error(self):
        raise GroupReferenceError("group not found")

    monkeypatch.setattr(DummyModule, "get_resource", raise_error)
    set_module_args(_base_args())

    with pytest.raises(AnsibleFailJson) as exc_info:
        DummyModule()

    assert exc_info.value.args[0]["msg"] == "group not found"


def test_missing_client_library_fails_cleanly(monkeypatch):
    """Fail when the Authentik client library is unavailable."""
    monkeypatch.setattr("plugins.module_utils.authentik_base_module.HAS_AUTHENTIK_CLIENT", False)
    set_module_args(_base_args())

    with pytest.raises(AnsibleFailJson):
        DummyModule()
