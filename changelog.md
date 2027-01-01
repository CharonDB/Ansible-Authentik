# Changelog

## 0.3.0

### Access control and RBAC

#### Modules

| Module | Purpose |
| --- | --- |
| `charondb.authentik.policies.expression` | Manage expression policy names, expressions and execution logging |

#### Lookup plugins

| Lookup plugin | Purpose |
| --- | --- |
| `charondb.authentik.policies.expression` | Retrieve expression policies by UUID or filter them by name and configuration |

## 0.2.0

### Lookup plugins and standardization

This release is intended for lab and development use and targets Authentik
server and Python SDK `2026.11.1`. The development Compose stack uses this
version for both the server and worker. Server `2026.2.3` omits user and
application fields required by the new SDK.

#### Modules

| Module | Purpose |
| --- | --- |
| `charondb.authentik.admin.file` | Use the SDK usage enum when listing and deleting media files |

#### Lookup plugins

The `charondb.authentik.core.user` lookup retrieves Authentik user objects.
Results now include read-only identifiers such as `pk` and `uuid`.

| Lookup plugin | Purpose |
| --- | --- |
| `charondb.authentik.admin.file` | List media metadata or match a file by exact name |
| `charondb.authentik.admin.settings` | Retrieve tenant settings and preserve sparse feature flags |
| `charondb.authentik.core.application` | Retrieve an application by slug or filter applications by exact name |
| `charondb.authentik.core.group` | Retrieve a group by UUID or filter groups and memberships |
| `charondb.authentik.core.user` | Filter users by username, active status, groups or roles |
| `charondb.authentik.providers.oauth2` | Retrieve OAuth2 provider metadata without client secrets |
| `charondb.authentik.providers.oauth2_secret` | Retrieve one client secret by exact provider name |

Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller.
Explicit arguments override Ansible variables, which override environment
values. TLS verification defaults to enabled.

Object lookups return lists, including for direct retrieval. Invalid selector
combinations and non-advancing pagination raise errors. SDK failures report
the lookup and available HTTP status without exposing response bodies.
Cleanup errors preserve the original request failure.

#### Migrating playbooks

Install the controller dependency with `python -m pip install authentik_client==2026.11.1`.

Replace legacy `charondb.authentik.core.users` calls with
`charondb.authentik.core.user`. A positional term now selects a username.
Use either a term or `username=`. Compare the fields you need if you
previously compared whole user dictionaries.

Users and OAuth2 providers return one page by default. Groups and applications
fetch all pages by default. An explicit `page` selects just that page.

```yaml
- name: Read all active users and the first page of groups
  ansible.builtin.set_fact:
    active_users: "{{ lookup('charondb.authentik.core.user', is_active=true, all_pages=true, page_size=50) }}"
    first_groups: "{{ lookup('charondb.authentik.core.group', page=1, page_size=50) }}"
  no_log: true
```

Provider metadata excludes client secrets. Set `provider_name` to an exact
provider name and use the scalar secret directly in a protected task.
Keep it out of debug output and cached facts.

```yaml
- name: Check that the provider has a client secret
  ansible.builtin.assert:
    that:
      - lookup('charondb.authentik.providers.oauth2_secret', provider_name) | length > 0
  no_log: true
  diff: false
```

#### Known limitations

This collection remains pre-production. In check mode, user and group creation
can skip validation of unknown group or parent names. These two cases remain
expected failures in the unit suite.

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

The `charondb.authentik.core.user` lookup retrieves Authentik user objects.
