# Authentik Core Modules

Manage core Authentik resources including users, groups, and applications.

## Modules

| Module | Description | Status |
|--------|-------------|--------|
| `user` | Manage Authentik user objects | 🧪 Unit tested |
| `group` | Manage Authentik group objects | 🔗 Integration Tested |
| `application` | Manage Authentik application objects | 🔗 Integration Tested |

## Module Status Legend

- **📋 Planned** - Planned for future implementation, not yet started
- **🔄 WIP** - Work in progress, early-stage development
- **✓ Usable** - Functional implementation, basic manual testing
- **🔗 Integration Tested** - End-to-end testing against live Authentik server
- **🧪 Unit Tested** - Comprehensive unit test coverage, all tests passing
- **✅ Production Ready** - Fully tested (integration + unit), stable API, recommended for production use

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
