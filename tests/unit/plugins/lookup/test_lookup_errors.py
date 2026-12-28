import traceback
from unittest.mock import Mock

import pytest
from ansible.errors import AnsibleError
from authentik_client import ApiException

from plugins.lookup.admin import file, settings
from plugins.lookup.core import application, group, user
from plugins.lookup.providers import oauth2, oauth2_secret
from plugins.module_utils import authentik_lookup_module

TOKEN = "fixture-api-token"
SECRET = "fixture-client-secret"
BODY = "fixture-private-response"
DETAIL = f"Authorization: Bearer {TOKEN}, client_secret={SECRET}, body={BODY}"


@pytest.fixture
def client_factory(monkeypatch):
    factory = Mock()
    monkeypatch.setattr(authentik_lookup_module, "AuthentikClient", factory)
    return factory


def make_lookup(module, **options):
    plugin = module.LookupModule()
    plugin.set_options = Mock()
    plugin.get_option = {"server_url": "https://example.invalid", "api_token": TOKEN, **options}.get
    return plugin


def public_error(plugin, terms=()):
    with pytest.raises(AnsibleError) as caught:
        plugin.run(terms)
    rendered = "".join(traceback.format_exception(caught.value))
    for value in (TOKEN, SECRET, BODY):
        assert value not in rendered
    return str(caught.value)


@pytest.mark.parametrize(
    "module,domain,operation,terms,options",
    [
        (user, "core", "core_users_list", [], {}),
        (
            group,
            "core",
            "core_groups_retrieve",
            [],
            {"group_uuid": "00000000-0000-4000-8000-000000000001"},
        ),
        (application, "core", "core_applications_retrieve", ["portal"], {}),
        (file, "admin", "admin_file_list", [], {}),
        (settings, "admin", "admin_settings_retrieve_without_preload_content", [], {}),
        (oauth2, "providers", "providers_oauth2_retrieve", [], {"id": 1}),
        (oauth2_secret, "providers", "providers_oauth2_list", ["portal"], {}),
    ],
)
@pytest.mark.parametrize("status", [403, 404, None])
def test_sdk_failure(client_factory, module, domain, operation, terms, options, status):
    plugin = make_lookup(module, **options)
    client = client_factory.return_value
    method = getattr(getattr(client, domain), operation)
    if status:
        error = ApiException(status=status, reason=DETAIL)
        error.body = DETAIL
    else:
        error = ValueError(DETAIL)
    method.side_effect = error
    message = public_error(plugin, terms)
    suffix = f" (HTTP {status})" if status else ""
    assert message == f"{plugin.lookup_name} lookup failed{suffix}"
    method.assert_called_once()
    client.close.assert_called_once_with()


@pytest.mark.parametrize("stage", ["options", "connect", "serialize", "close", "request_and_close"])
def test_failure_during_client_lifecycle(client_factory, stage):
    plugin = make_lookup(user)
    client = client_factory.return_value
    client.core.core_users_list.return_value.results = []
    if stage == "options":
        plugin.set_options.side_effect = AnsibleError(DETAIL)
    elif stage == "connect":
        client_factory.side_effect = RuntimeError(DETAIL)
    elif stage == "serialize":
        plugin.serialize_results = Mock(side_effect=RuntimeError(DETAIL))
    else:
        client.close.side_effect = RuntimeError(DETAIL)
        if stage == "request_and_close":
            client.core.core_users_list.side_effect = ApiException(status=403, reason=DETAIL)
    message = public_error(plugin)
    if stage == "options":
        client_factory.assert_not_called()
    if stage in ("options", "connect"):
        client.close.assert_not_called()
    else:
        client.close.assert_called_once_with()
    if stage == "request_and_close":
        assert "HTTP 403" in message
    if stage == "close":
        assert "Unable to close" in message


@pytest.mark.parametrize("count", [0, 2])
def test_group_reference_error_omits_input(client_factory, count):
    client = client_factory.return_value
    client.core.core_groups_list.return_value.results = [Mock()] * count
    assert "missing or ambiguous" in public_error(make_lookup(user, groups=[DETAIL]))
    client.core.core_users_list.assert_not_called()
    client.close.assert_called_once_with()


def test_non_numeric_status_is_never_echoed(client_factory):
    client = client_factory.return_value
    client.core.core_users_list.side_effect = ApiException(status=DETAIL)
    assert public_error(make_lookup(user)) == "User lookup failed"
