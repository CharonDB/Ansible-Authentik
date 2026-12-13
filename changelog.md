# Changelog

## 0.1.0

### Initial release

This release is intended for lab and development use and targets Authentik
server `2026.2.3`.
Collection releases are versioned independently so they can deliver updates
while targeting the same Authentik server version.

#### Modules

| Module | Purpose |
| --- | --- |
| `charondb.authentik.admin.file` | Manage files in Authentik media storage |
| `charondb.authentik.admin.settings` | Manage Authentik system settings |
| `charondb.authentik.core.application` | Manage applications |
| `charondb.authentik.core.group` | Manage groups |
| `charondb.authentik.core.user` | Manage users |
| `charondb.authentik.providers.oauth2` | Manage OAuth2 providers |

#### Lookup plugins

The `charondb.authentik.core.users` lookup retrieves Authentik user objects.
