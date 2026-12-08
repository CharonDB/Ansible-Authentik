# Authentik Flow Modules

Manage Authentik flow objects and configurations.

## Modules

| Module | Description | Status |
|--------|-------------|--------|
| (None yet) | No flow modules currently implemented | 📋 Planned |

## Module Status Legend

- **📋 Planned** - Planned for future implementation, not yet started
- **🔄 WIP** - Work in progress, early-stage development
- **✓ Usable** - Functional implementation, basic manual testing
- **🔗 Integration Tested** - End-to-end testing against live Authentik server
- **🧪 Unit Tested** - Comprehensive unit test coverage, all tests passing
- **✅ Production Ready** - Fully tested (integration + unit), stable API, recommended for production use

## Usage

Use `module_defaults` to set connection parameters for all flow modules at once:

```yaml
- name: Manage Authentik flows
  hosts: localhost
  gather_facts: false

  module_defaults:
    group/charondb.authentik.flows:
      server_url: "https://authentik.example.com"
      api_token: "{{ lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN') }}"
      verify_ssl: true

  tasks:
    # Flow module tasks will be added here
```

For detailed module documentation, see the individual module documentation files (`.yml` files in this directory).
