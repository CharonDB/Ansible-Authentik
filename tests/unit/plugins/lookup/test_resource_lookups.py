from unittest.mock import MagicMock, Mock, call
from uuid import UUID

import pytest
from ansible.errors import AnsibleError
from authentik_client import AdminApi, CoreApi, ProvidersApi, UsageEnum

from plugins.lookup.admin import file, settings
from plugins.lookup.core import application, group, user
from plugins.lookup.providers import oauth2
from plugins.module_utils import authentik_lookup_module


@pytest.fixture
def run_lookup(monkeypatch):
    def run(module, terms=(), **kwargs):
        options = dict(server_url="https://example.invalid", api_token="fixture-token", **kwargs)
        plugin = module.LookupModule()
        monkeypatch.setattr(plugin, "set_options", Mock())
        monkeypatch.setattr(plugin, "get_option", options.get)
        return plugin.run(terms)[0]

    client = Mock()
    monkeypatch.setattr(authentik_lookup_module, "AuthentikClient", Mock(return_value=client))
    return run, client


PAGINATED = [
    (group, "core_groups_list"),
    (application, "core_applications_list"),
    (user, "core_users_list"),
    (oauth2, "providers_oauth2_list"),
]


@pytest.fixture(params=PAGINATED, ids=lambda item: item[1])
def paginated(request, run_lookup, mock_api):
    module, operation = request.param
    run, client = run_lookup
    if module is oauth2:
        api = client.providers = mock_api(ProvidersApi)
    else:
        api = client.core = mock_api(CoreApi)
    return run, module, operation, getattr(api, operation)


@pytest.mark.parametrize(
    "options", [{"all_pages": True}, {"all_pages": False}, {"page": 2, "all_pages": True}]
)
def test_pages(paginated, load_response, options):
    run, module, operation, fetch = paginated
    first, last = load_response(operation), load_response(operation)
    first.pagination.next = 2.0
    last.pagination.next = 0
    last.results[0].name = "Second"
    fetch.side_effect = [first, last]
    filters = {"page_size": 1, "search": "test"}
    expected = [call(**filters, **({"page": 2} if "page" in options else {}))]
    if options == {"all_pages": True}:
        expected.append(call(page=2, **filters))
    results = run(module, **options, **filters)
    assert fetch.call_args_list == expected
    assert len(results) == len(expected)
    assert str(results[0]["pk"]) == str(first.results[0].pk)
    if module is oauth2:
        assert all("client_secret" not in item for item in results)
    if module is user:
        assert type(results[0]["type"]) is str
        assert results[0]["type"] == "internal"
        assert results[0]["uuid"] == str(first.results[0].uuid)
    if len(expected) > 1:
        assert results[-1]["name"] == "Second"


def test_repeated_page_stops(paginated, load_response):
    run, module, operation, fetch = paginated
    fetch.return_value = load_response(operation)
    fetch.return_value.pagination.next = 1
    with pytest.raises(AnsibleError, match="non-advancing"):
        run(module, all_pages=True)
    fetch.assert_called_once_with()


def test_empty_page(paginated, load_response):
    run, module, operation, fetch = paginated
    fetch.return_value = load_response(operation, variant="empty")
    fetch.return_value.pagination.next = 0
    assert run(module, all_pages=True) == []
    fetch.assert_called_once_with()


@pytest.mark.parametrize("key", ["page", "page_size"])
def test_invalid_page_before_request(paginated, key):
    run, module, _, fetch = paginated
    with pytest.raises(AnsibleError, match=key):
        run(module, **{key: 0})
    fetch.assert_not_called()


def test_username_term_with_filters(run_lookup, mock_api, mock_response):
    run, client = run_lookup
    client.core = mock_api(CoreApi)
    mock_response(client.core, "core_users_list")
    run(user, ["test-user"], is_active=False)
    client.core.core_users_list.assert_called_once_with(username="test-user", is_active=False)


def test_group_by_uuid(run_lookup, mock_response, mock_api):
    run, client = run_lookup
    client.core = mock_api(CoreApi)
    obj = mock_response(client.core, "core_groups_retrieve")
    result = run(group, group_uuid=str(obj.pk), include_users=False)
    assert result[0]["pk"] == str(obj.pk)
    client.core.core_groups_retrieve.assert_called_once_with(
        group_uuid=UUID(str(obj.pk)), include_users=False
    )


def test_application_by_slug(run_lookup, mock_response, mock_api):
    run, client = run_lookup
    client.core = mock_api(CoreApi)
    obj = mock_response(client.core, "core_applications_retrieve")
    assert run(application, [obj.slug])[0]["slug"] == obj.slug
    client.core.core_applications_retrieve.assert_called_once_with(slug=obj.slug)


@pytest.mark.parametrize(
    "module,terms,kwargs",
    [
        (user, ["alice"], {"username": "bob"}),
        (user, ["a", "b"], {}),
        (application, ["portal"], {"slug": "duplicate"}),
        (application, [], {"slug": "portal", "page": 1}),
        (group, ["bad"], {}),
        (group, [str(UUID(int=1))], {"is_superuser": False}),
        (file, [" "], {}),
        (file, ["logo"], {"search": "logo"}),
        (settings, ["unexpected"], {}),
    ],
)
def test_invalid_selectors_before_sdk(run_lookup, module, terms, kwargs):
    run, client = run_lookup
    with pytest.raises(AnsibleError):
        run(module, terms, **kwargs)
    assert client.mock_calls == [call.close()]


@pytest.mark.parametrize("name", [None, "Test Resource", "Test"])
def test_file_filters(run_lookup, mock_api, mock_response, name):
    run, client = run_lookup
    client.admin = mock_api(AdminApi)
    mock_response(client.admin, "admin_file_list")
    result = run(file, name=name, usage="media", manageable_only=False)
    assert [item["name"] for item in result] == ([] if name == "Test" else ["Test Resource"])
    assert client.admin.admin_file_list.call_args.kwargs["usage"] is UsageEnum.MEDIA
    client.admin.admin_file_list.assert_called_once_with(
        usage="media", manageable_only=False, **({"search": name.lower()} if name else {})
    )


@pytest.mark.parametrize(
    "status,body",
    [(200, b'{"flags":{"flows_continuous_login":false}}'), (403, b"private"), (200, b"[]")],
)
def test_settings_response(run_lookup, mock_api, status, body):
    run, client = run_lookup
    client.admin = mock_api(AdminApi)
    response = MagicMock(status=status)
    response.read.return_value = body
    client.admin.admin_settings_retrieve_without_preload_content.return_value = response
    if status == 200 and body.startswith(b"{"):
        assert run(settings) == [{"flags": {"flows_continuous_login": False}}]
    else:
        with pytest.raises(AnsibleError) as error:
            run(settings)
        assert "private" not in str(error.value)
    response.__exit__.assert_called_once()


@pytest.mark.parametrize("all_pages", [False, True])
@pytest.mark.parametrize("name", ["Test Resource", "missing"])
def test_application_name_excludes_unrelated_results(
    run_lookup, mock_api, mock_response, name, all_pages
):
    run, client = run_lookup
    client.core = mock_api(CoreApi)
    page = mock_response(client.core, "core_applications_list")
    page.pagination.next = 0
    page.results.append(page.results[0].model_copy(update={"name": "Unrelated"}))
    result = run(application, name=name, all_pages=all_pages)
    assert [app["name"] for app in result] == ([] if name == "missing" else [name])
    client.core.core_applications_list.assert_called_once_with(name=name)
