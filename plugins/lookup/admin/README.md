# Authentik admin lookups

Both lookups are read-only. Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller.

| Plugin | Result | Verification |
|---|---|---|
| [file](file.yml) | File metadata filtered by usage, search or exact name | Unit and live tests |
| [settings](settings.yml) | One tenant settings dictionary in a list, preserving sparse flags | Unit and live tests |

Use `name` for a case-sensitive file match or `search` for a server-side search.
The file lookup defaults to `usage='media'` and never downloads file contents.

```yaml
- name: Read media metadata and the tenant page size
  ansible.builtin.set_fact:
    logos: "{{ lookup('charondb.authentik.admin.file', name='logo.svg') }}"
    page_size: "{{ lookup('charondb.authentik.admin.settings')[0].pagination_default_page_size }}"
  no_log: true
```
