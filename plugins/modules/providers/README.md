# Authentik Provider Modules

Manage Authentik authentication and service providers.

## Modules

| Module | Description | Unit tests |
|--------|-------------|------------|
| `oauth2` | Manage OAuth2 provider instances | [🧪 Implemented](../../../tests/unit/plugins/modules/providers/oauth2/test_oauth2.py) |

The OAuth2 tests cover provider creation, updates, deletion, check mode,
flow resolution, redirect URIs, and redaction of supplied, generated, and existing client secrets.

Client secrets are masked by default. To register a secret returned by Authentik,
set `include_client_secret: true` and use `no_log: true` on the task and any
task that reads the secret. Set `diff: false` on those tasks and avoid cached facts.
Ansible continues to redact secrets supplied as module arguments.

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
        authorization_flow: "default-provider-authorization-implicit-consent"
        invalidation_flow: "default-invalidation-flow"
        state: present
```

For detailed module documentation, see the individual module documentation files (`.yml` files in this directory).
