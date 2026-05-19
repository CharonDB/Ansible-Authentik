# authentik.authentik

Ansible collection for automating the configuration and operational tasks of [Authentik](https://goauthentik.io) using the Authentik Python client.

## Requirements

- Python 3.10+
- `ansible-core` >= 2.15
- `authentik-client` Python package

```bash
pip install authentik-client
```

## Installation

```bash
ansible-galaxy collection install authentik.authentik
```

Or from source:

```bash
git clone https://github.com/charondb/Ansible-Authentik
cd Ansible-Authentik
make ansible-install-collection
```

## Usage

Use `module_defaults` to set the connection parameters once for all modules in the collection, instead of repeating them on every task:

```yaml
- name: Manage Authentik resources
  hosts: localhost
  gather_facts: false
  collections:
    - authentik.authentik

  module_defaults:
    group/authentik.authentik.all:
      server_url: "https://authentik.example.com"
      api_token: "{{ lookup('env', 'AUTHENTIK_API_TOKEN') }}"
      verify_ssl: true
      timeout: 30

  tasks:
    - name: Create an application
      authentik.authentik.core.application:
        name: "My App"
        slug: "my-app"
        state: present
```

Connection parameters (`server_url`, `api_token`, `api_token_id`, `verify_ssl`, `timeout`) can all be set this way and will apply to every module in the collection automatically.

## Modules

| Module | Description | Status
|---|---|---|
| `core.application` | Manage Authentik application objects | WIP |

## License

GPLv3 — see [LICENSE](LICENSE).
