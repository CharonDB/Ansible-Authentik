# Authentik Core Lookup Plugins

Lookup plugins for retrieving core Authentik resources.

## Lookup Plugins

| Plugin | Description | Status |
|--------|-------------|--------|
| [user](user.yml) | Look up users by username and filters | Shared lookup tests and live pagination checks |
| [group](group.yml) | Retrieve by UUID or filter groups and memberships | Unit and live tests |
| [application](application.yml) | Retrieve by slug or filter applications | Unit and live tests |

## Usage

Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller.
User lookups return one page by default. Pass `all_pages=true` to retrieve all
matches. A positional username is equivalent to `username=`. Group and
application lists fetch all pages by default. Use `page=1` or
`all_pages=false` for one page. A UUID or slug selects a single object
and cannot be combined with list filters. Results are always lists.

```yaml
- name: Read account, group and application metadata
  ansible.builtin.set_fact:
    accounts: "{{ lookup('charondb.authentik.core.user', username='jdoe') }}"
    teams: "{{ lookup('charondb.authentik.core.group', name='Engineering', include_users=false) }}"
    portals: "{{ lookup('charondb.authentik.core.application', slug='portal') }}"
  no_log: true
```
