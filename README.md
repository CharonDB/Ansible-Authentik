# charondb.authentik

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
ansible-galaxy collection install charondb.authentik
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

## Modules

| Module | Description | Status
|---|---|---|
| `core.user` | Manage Authentik user objects | WIP |
| `core.group` | Manage Authentik group objects | Planned |
| `core.application` | Manage Authentik application objects | Planned |

## License

GPLv3 — see [LICENSE](LICENSE).
