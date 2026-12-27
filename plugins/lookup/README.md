# Authentik Lookup Plugins

Lookup plugins for retrieving Authentik resources.

## Connection options

All seven lookups resolve each connection setting independently, in order from
left to right. An explicit argument overrides the Ansible variable, which
overrides the controller environment or default.

| Lookup argument | Ansible variable | Environment or default |
|---|---|---|
| `server_url` | `authentik_server_url` | `AUTHENTIK_SERVER_URL` (required if omitted elsewhere) |
| `api_token` | `authentik_api_token` | `AUTHENTIK_API_TOKEN` (required if omitted elsewhere) |
| `verify_ssl` | `authentik_verify_ssl` | `true` |

Keep TLS verification enabled. Supply tokens through a protected controller
environment or encrypted variables. Avoid printing credentials or secrets.

In v0.2.0, `core.user` also reads the URL and token from the environment.
Existing explicit arguments continue to work. Connection variables may use
Jinja expressions, including references to Ansible Vault variables.

## Lookup Domains

Lookup plugins are organized by domain. See the domain-specific README for detailed plugin information and status:

| Domain | Description | Plugins |
|--------|-------------|---------|
| **[Core](core/README.md)** | Users, groups, applications | `user`, `group`, `application` |
| **[Admin](admin/README.md)** | Media files and tenant settings | `file`, `settings` |
| **[Providers](providers/README.md)** | OAuth2 providers and client secrets | `oauth2`, `oauth2_secret` |

Each domain has its own lookup status tracking. See the individual domain READMEs for complete lookup lists and implementation status.
