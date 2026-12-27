# Authentik Admin Modules

Manage tenant-wide Authentik settings and files in media storage.

## Modules

| Module | Description | Unit tests |
|--------|-------------|------------|
| `admin.settings` | Read tenant settings and update supplied fields or feature flags | [🧪 Implemented](../../../tests/unit/plugins/modules/admin/settings/test_settings.py) |
| `admin.file` | Upload missing files and delete existing files by exact storage name | [🧪 Implemented](../../../tests/unit/plugins/modules/admin/file/test_file.py) |

Both modules support check mode. Previous integration tests ran against
Authentik 2026.2.3.

## Usage

Set the connection parameters for both modules with `module_defaults`:

```yaml
- name: Manage Authentik admin resources
  hosts: localhost
  gather_facts: false

  module_defaults:
    charondb.authentik.admin.settings:
      server_url: https://authentik.example.com
    charondb.authentik.admin.file:
      server_url: https://authentik.example.com

  tasks:
    - name: Retain events for 30 days
      charondb.authentik.admin.settings:
        event_retention: days=30

    - name: Upload the company logo if it is missing
      charondb.authentik.admin.file:
        name: branding/company-logo.svg
        src: "{{ playbook_dir }}/files/company-logo.svg"
        state: present
```

The examples use the `AUTHENTIK_API_TOKEN` environment variable for authentication.
The settings module manages only the fields supplied. The file module keeps
an existing file with the same storage name, even if the source contents differ.
The source path is resolved on the host running the module.

See the [settings module documentation](settings.yml) and [file module documentation](file.yml) for all options and return values.
