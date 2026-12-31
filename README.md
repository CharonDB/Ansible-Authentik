<p align="center">
  <img src="assets/github-splash.svg"
       alt="charondb.authentik — Identity as Code."
       width="100%">
</p>

<p align="center">
  <a href="https://galaxy.ansible.com/ui/repo/published/charondb/authentik/">
    <img src="https://img.shields.io/badge/Ansible%20Galaxy-Collection-DF8258?logo=ansible">
  </a>
  <a href="https://galaxy.ansible.com/ui/repo/published/charondb/authentik/">
    <img src="https://img.shields.io/ansible/collection/v/charondb/authentik?color=DF8258&label=Version">
  </a>
  <a href="https://galaxy.ansible.com/ui/repo/published/charondb/authentik/">
    <img src="https://img.shields.io/ansible/collection/d/charondb/authentik?color=DF8258&label=Downloads">
  </a>
</p>

Ansible collection for automating the configuration and operational tasks of [Authentik](https://goauthentik.io) using the Authentik Python client.

> [!WARNING]
> **This collection is still pre-production.** All six [resource modules](plugins/modules/README.md) have unit tests. Two check-mode validation issues remain in the [core modules](plugins/modules/core/README.md).
>
> Contributions are welcome, especially tests that expand coverage for existing modules.

See the [changelog](changelog.md) for release notes.

## Project motivation

I originally started this collection to make it easier to provision lab environments. After setting up single sign-on (SSO) for my self-hosted services at home, I also wanted a way to rebuild my Authentik configuration as part of disaster recovery. Since I use Ansible to manage service configuration, Authentik was one of the services I wanted to provision the same way.

## Requirements

- Python compatible with your Ansible and SDK versions (development uses 3.12)
- `ansible-core` >= 2.15 (development dependencies pin 2.20.5)
- `authentik-client` 2026.11.1

```bash
python -m pip install 'ansible-core>=2.15' authentik-client==2026.11.1
```

Use Authentik 2026.11.1 with the pinned SDK. Server 2026.2.3 omits
`password_locked` on users and `pbm_uuid` on applications, which prevents
the 2026.11.1 SDK from loading those records.

## Installation

```bash
ansible-galaxy collection install charondb.authentik
```

To install the current source checkout, run the following commands.

```bash
git clone https://github.com/charondb/Ansible-Authentik
cd Ansible-Authentik
make ansible-install-collection
```

## Usage

Example playbooks live in [playbooks/examples](playbooks/examples).
Use a development instance with non-sensitive data. Set `AUTHENTIK_SERVER_URL`
and `AUTHENTIK_API_TOKEN` on the controller before running it.

```bash
ansible-playbook -i localhost, charondb.authentik.examples.lookup_users -e authentik_username=akadmin
```

Use `module_defaults` to set the connection parameters once for the core action group.

```yaml
- name: Manage Authentik resources
  hosts: localhost
  gather_facts: false

  module_defaults:
    group/charondb.authentik.core:
      server_url: "https://authentik.example.com"
      api_token: "{{ lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN') }}"
      verify_ssl: true

  tasks:
    - name: Ensure a user is present
      charondb.authentik.core.user:
        username: jdoe
        email: jdoe@example.com
        state: present
```

Connection parameters (`server_url`, `api_token`, `verify_ssl`) can all be set this way and will apply to every module in the `core` action group automatically.

## Module Domains

Modules are organized by domain. See the domain-specific README for detailed module information and status:

| Domain | Description | Modules |
|--------|-------------|---------|
| **[Admin](plugins/modules/admin/README.md)** | Tenant settings and media files | `settings`, `file` |
| **[Core](plugins/modules/core/README.md)** | Users, groups, applications | `user`, `group`, `application` |
| **[Providers](plugins/modules/providers/README.md)** | OAuth2 and other auth providers | `oauth2` |
| **[Flows](plugins/modules/flows/README.md)** | Flow management | (None yet) |

Each domain has its own module status tracking. See the individual domain READMEs for complete module lists and implementation status.

## Lookup plugins

All seven lookups run on the controller. Set `AUTHENTIK_SERVER_URL` and
`AUTHENTIK_API_TOKEN` there. Explicit options override Ansible variables,
which override environment values. TLS verification defaults to enabled.

| Domain | Lookups | Default result |
|---|---|---|
| [Core](plugins/lookup/core/README.md) | `core.user`, `core.group`, `core.application` | One page of users, all matching groups or applications |
| [Admin](plugins/lookup/admin/README.md) | `admin.file`, `admin.settings` | File metadata or a list containing one settings object |
| [Providers](plugins/lookup/providers/README.md) | `providers.oauth2`, `providers.oauth2_secret` | One page of metadata or a single secret string |

When migrating from `core.users`, use `core.user`. A positional term now
selects a username. See the [lookup guide](plugins/lookup/README.md) for
pagination, selector rules and changes to returned fields. Protect tasks
that read or use a client secret with `no_log: true` and `diff: false`.

## Development

Clone the repository into `ansible_collections/charondb/authentik` for
`ansible-test`. From the collection root, use a Python 3.12 virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
test -f .env || cp .env.example .env
docker compose up -d
```

Compose starts PostgreSQL, the Authentik server and a worker. Both Authentik
services default to 2026.11.1. On first boot the worker uses the bootstrap
credentials in `.env`. Keep that file private. Supply the matching API token
through a protected environment variable or enter it at the Bash prompt.

```bash
export ANSIBLE_COLLECTIONS_PATH="$(realpath ../../..)"
export AUTHENTIK_SERVER_URL=http://localhost:9000/api/v3
read -rsp 'Development API token: ' AUTHENTIK_API_TOKEN
export AUTHENTIK_API_TOKEN
ansible-playbook -i localhost, playbooks/lookup/pagination.yml
ansible-playbook -i localhost, playbooks/lookup/resource_lookups.yml
```

Run `.venv/bin/pytest tests/unit -rx` for resource, shared utility and lookup
tests. CI runs these unit tests with coverage for both `plugins/modules/` and `plugins/lookup/`, checks Ruff lint, and formatting on pull requests. Live checks require a
separate development instance.

To run the unit tests with module coverage before local merge commits,
install the repository's Git hook:

```bash
git config --local core.hooksPath .githooks
```

This replaces any existing `core.hooksPath` setting. Git does not run the
`pre-merge-commit` hook for fast-forward or squash merges, or after resolving
merge conflicts. GitHub merges rely on CI rather than local hooks.

Keep lookup options synchronized between inline Python documentation and
adjacent YAML. Resource module documentation lives in adjacent YAML.

Use `make dev-down` to stop the stack and retain its data. `make dev-reset`
deletes the development data.

## License

GPLv3 — see [LICENSE](LICENSE).
