# Authentik Core Lookup Plugins

Lookup plugins for retrieving core Authentik resources.

## Lookup Plugins

| Plugin | Description | Status |
|--------|-------------|--------|
| `group` | Look up groups by UUID or list matching groups across pages | 🔄 WIP |
| `user` | Look up Authentik user objects | ✅ Production Ready |

## Lookup Status Legend

- **📋 Planned** - Planned for future implementation, not yet started
- **🔄 WIP** - Work in progress, early-stage development
- **✓ Usable** - Functional implementation, basic manual testing
- **🔗 Integration Tested** - End-to-end testing against live Authentik server
- **🧪 Unit Tested** - Comprehensive unit test coverage, all tests passing
- **✅ Production Ready** - Fully tested (integration + unit), stable API, recommended for production use

## Usage

```yaml
- name: Look up Authentik users
  hosts: localhost
  gather_facts: false

  tasks:
    - name: Find user by username
      charondb.authentik.core.user:
        server_url: "https://authentik.example.com"
        api_token: "{{ lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN') }}"
        authentik_username: jdoe
      register: user_result

    - name: Display user info
      debug:
        msg: "Found user: {{ user_result.results[0] }}"
```

For detailed lookup documentation, see the individual lookup documentation files (`.yml` files in this directory).
