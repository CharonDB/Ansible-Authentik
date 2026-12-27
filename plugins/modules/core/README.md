# Authentik Core Modules

Manage core Authentik resources including users, groups, and applications.

## Modules

| Module | Description | Unit tests |
|--------|-------------|------------|
| `user` | Manage Authentik user objects | [🧪 Implemented](../../../tests/unit/plugins/modules/core/user/test_user.py) |
| `group` | Manage Authentik group objects | [🧪 Implemented](../../../tests/unit/plugins/modules/core/group/test_group.py) |
| `application` | Manage Authentik application objects | [🧪 Implemented](../../../tests/unit/plugins/modules/core/application/test_application.py) |

The user and group suites each have one expected failure. During creation in
check mode, `user` skips validation of unknown group names and `group` skips
validation of unknown parent group names.

## Usage

Use `module_defaults` to set connection parameters for all core modules at once:

```yaml
- name: Manage Authentik core resources
  hosts: localhost
  gather_facts: false

  module_defaults:
    group/charondb.authentik.core:
      server_url: "https://authentik.example.com"
      api_token: "{{ lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN') }}"
      verify_ssl: true

  tasks:
    - name: Create a user
      charondb.authentik.core.user:
        username: jdoe
        email: jdoe@example.com
        state: present

    - name: Create a group
      charondb.authentik.core.group:
        name: developers
        state: present

    - name: Create an application
      charondb.authentik.core.application:
        name: my-app
        slug: my-app
        state: present
```

For detailed module documentation, see the individual module documentation files (`.yml` files in this directory).
