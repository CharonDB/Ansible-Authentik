# Authentik Lookup Plugins

Lookup plugins for retrieving Authentik resources.

## Lookup Domains

Lookup plugins are organized by domain. See the domain-specific README for detailed plugin information and status:

| Domain | Description | Plugins |
|--------|-------------|---------|
| **[Core](core/README.md)** | Users, groups, applications | `user`, `group`, `application` |
| **[Admin](admin/README.md)** | Media files and tenant settings | `file`, `settings` |
| **[Providers](providers/README.md)** | OAuth2 providers and client secrets | `oauth2`, `oauth2_secret` |

Each domain has its own lookup status tracking. See the individual domain READMEs for complete lookup lists and implementation status.
