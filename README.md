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

- Python 3.10+
- `ansible-core` >= 2.15 (release smoke checks use 2.20.5)
- `authentik-client` 2026.2.3

```bash
python -m pip install authentik-client==2026.2.3
```

## Installation

```bash
ansible-galaxy collection install charondb.authentik
```

Or from source:

```bash
git clone https://github.com/charondb/Ansible-Authentik
cd Ansible-Authentik
make ansible-install-collection
```

## Usage

Example playbooks live in [playbooks/examples](playbooks/examples). After setting
`AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN`, look up a user with:

```bash
ansible-playbook -i localhost, charondb.authentik.examples.lookup_users -e authentik_username=akadmin
```

Use `module_defaults` to set the connection parameters once for all modules in the collection, instead of repeating them on every task:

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

## Lookup Modules

| Module | Description | Status |
|--------|-------------|--------|
| `core.users` | Look up Authentik user objects | ✅ Usable |
| `core.groups` | Look up Authentik group objects | 🔄 WIP |
| `core.applications` | Look up Authentik application objects | 📋 Planned |


## Development

Module documentation lives in adjacent YAML files; lookup documentation remains
in Python so Ansible can load its options.

A local Authentik instance for testing the collection:

```bash
cp .env.example .env          # local-dev credentials, tweak if you like
docker compose up -d          # or: make dev-up
```

This starts PostgreSQL + Authentik server + worker (no Redis — dropped upstream in
Authentik 2025.10). On first boot it bootstraps an admin user and a static API token
from `.env`. Point the collection at it:

```bash
export AUTHENTIK_SERVER_URL="http://localhost:9000/api/v3"
export AUTHENTIK_API_TOKEN="authentik-dev-api-token"   # AUTHENTIK_BOOTSTRAP_TOKEN from .env
ansible-playbook -i localhost, playbooks/main.yml -e "authentik_server_url=$AUTHENTIK_SERVER_URL"
```

`make dev-down` stops it (data kept); `make dev-reset` destroys it and all data.

## License

GPLv3 — see [LICENSE](LICENSE).
