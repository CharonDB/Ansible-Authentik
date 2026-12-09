# Authentik Provider Modules

Manage Authentik authentication and service providers.

## Modules

| Module | Description | Status |
|--------|-------------|--------|
| `oauth2` | Manage OAuth2 provider instances | ✅ Production Ready |

## Module Status Legend

- **📋 Planned** - Planned for future implementation, not yet started
- **🔄 WIP** - Work in progress, early-stage development
- **✓ Usable** - Functional implementation, basic manual testing
- **🔗 Integration Tested** - End-to-end testing against live Authentik server
- **🧪 Unit Tested** - Comprehensive unit test coverage, all tests passing
- **✅ Production Ready** - Fully tested, stable API, recommended for production use

## Usage

Use `module_defaults` to set connection parameters for all provider modules at once:

```yaml
- name: Manage Authentik providers
  hosts: localhost
  gather_facts: false

  module_defaults:
    group/charondb.authentik.providers:
      server_url: "https://authentik.example.com"
      api_token: "{{ lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN') }}"
      verify_ssl: true

  tasks:
    - name: Create OAuth2 provider
      charondb.authentik.providers.oauth2:
        name: "My OAuth2 Provider"
        client_type: confidential
        authorization_flow: "default-authorization-flow"
        state: present
```

For detailed module documentation, see the individual module documentation files (`.yml` files in this directory).
