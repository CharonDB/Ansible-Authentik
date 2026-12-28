import ast
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import yaml
from ansible.errors import AnsibleError
from ansible.plugins.loader import init_plugin_loader, lookup_loader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[4]
LOOKUPS = sorted((ROOT / "plugins/lookup").glob("*/*.py"))


@pytest.fixture(scope="module")
def collection(tmp_path_factory):
    # Exercise the real plugin loader even when pytest runs outside a collection tree.
    root = tmp_path_factory.mktemp("collections")
    path = root / "ansible_collections/charondb/authentik"
    path.parent.mkdir(parents=True)
    path.symlink_to(ROOT, target_is_directory=True)
    init_plugin_loader(prefix_collections_path=[str(root)])


@pytest.fixture(params=LOOKUPS, ids=lambda path: path.stem)
def lookup(collection, request, monkeypatch):
    path = request.param
    name = f"charondb.authentik.{path.parent.name}.{path.stem}"
    monkeypatch.delenv("AUTHENTIK_SERVER_URL", raising=False)
    monkeypatch.delenv("AUTHENTIK_API_TOKEN", raising=False)
    templar = Templar(
        variables={"host": "https://vars.invalid", "token": "vars-token", "tls": False}
    )
    plugin = lookup_loader.get(name, templar=templar)
    plugin.exec_lookup = Mock(return_value=[])
    plugin.serialize_results = Mock(return_value=[])
    return plugin


@pytest.mark.parametrize("path", LOOKUPS, ids=lambda path: path.stem)
def test_lookup_documentation_matches_yaml(path):
    doc = next(
        ast.literal_eval(n.value)
        for n in ast.parse(path.read_text()).body
        if isinstance(n, ast.Assign) and n.targets[0].id == "DOCUMENTATION"
    )
    inline = yaml.safe_load(doc)
    assert inline["name"] == path.stem
    assert inline == yaml.safe_load(path.with_suffix(".yml").read_text())["DOCUMENTATION"]


@pytest.mark.parametrize("source", ["env", "vars", "direct"])
def test_connection_precedence(lookup, monkeypatch, source):
    monkeypatch.setenv("AUTHENTIK_SERVER_URL", "https://env.invalid")
    monkeypatch.setenv("AUTHENTIK_API_TOKEN", "env-token")
    variables = {}
    direct = {}
    if source == "vars":
        variables = {
            "authentik_server_url": trust_as_template("{{ host }}"),
            "authentik_api_token": trust_as_template("{{ token }}"),
            "authentik_verify_ssl": trust_as_template("{{ tls }}"),
        }
    if source == "direct":
        variables = {
            f"authentik_{key}": trust_as_template("{{ undefined_value }}")
            for key in ("server_url", "api_token", "verify_ssl")
        }
        direct = {
            "server_url": "https://direct.invalid",
            "api_token": "direct-token",
            "verify_ssl": True,
        }
    with patch(
        "ansible_collections.charondb.authentik.plugins.module_utils.authentik_lookup_module.AuthentikClient"
    ) as factory:
        lookup.run([], variables=variables, **direct)
    factory.assert_called_once_with(
        host=f"https://{source}.invalid", token=f"{source}-token", verify_ssl=source != "vars"
    )


@pytest.mark.parametrize("missing", ["server_url", "api_token"])
def test_missing_credentials(lookup, missing):
    options = {"server_url": "https://example.invalid", "api_token": "synthetic-token"}
    del options[missing]
    with pytest.raises(AnsibleError, match=missing) as exc:
        lookup.run([], **options)
    assert "synthetic-token" not in str(exc.value)
    lookup.exec_lookup.assert_not_called()
