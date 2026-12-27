# Authentik Core Lookup Plugins

Lookup plugins for retrieving core Authentik resources.

## Lookup Plugins

| Plugin | Description | Status |
|--------|-------------|--------|
| `user` | Look up Authentik user objects | ✅ Production Ready |
| [group](group.yml) | Retrieve by UUID or filter groups and memberships | Unit and live tests |
| [application](application.yml) | Retrieve by slug or filter applications | Unit and live tests |

## Usage

Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller.
Group and application lists fetch all pages by default. Use `page=1` or
`all_pages=false` for one page. A UUID or slug selects a single object
and cannot be combined with list filters. Results are always lists.

```yaml
- name: Read account, group and application metadata
  ansible.builtin.set_fact:
    accounts: >-
      {{ lookup('charondb.authentik.core.user', username='jdoe',
                server_url=lookup('ansible.builtin.env', 'AUTHENTIK_SERVER_URL'),
                api_token=lookup('ansible.builtin.env', 'AUTHENTIK_API_TOKEN')) }}
    teams: "{{ lookup('charondb.authentik.core.group', name='Engineering', include_users=false) }}"
    portals: "{{ lookup('charondb.authentik.core.application', slug='portal') }}"
  no_log: true
```
