# Provider Implementation Plan

This plan establishes shared provider behavior before implementing every provider type.

## Target namespace

Concrete modules use the singular `provider` namespace with no redundant suffix:

```text
charondb.authentik.provider.oauth2
charondb.authentik.provider.microsoftentra
charondb.authentik.provider.ldap
```

Project layout:

```text
plugins/
├── module_utils/
│   ├── authentik_provider_domain_module.py
│   └── authentik_lookup_module.py
├── lookup/
│   └── providers.py
└── modules/
    └── provider/
        ├── oauth2.py
        ├── microsoftentra.py
        ├── ldap.py
        ├── saml.py
        ├── scim.py
        ├── proxy.py
        ├── rac.py
        ├── radius.py
        ├── ssf.py
        ├── wsfederation.py
        └── googleworkspace.py
```

The plural lookup is intentionally separate:

```text
lookup('charondb.authentik.providers', ...)
```

Modules change state; the lookup returns provider records.

## Milestone 1: Provider lookup behavior in the domain base

Create:

```text
plugins/module_utils/authentik_provider_domain_module.py
tests/unit/plugins/module_utils/test_authentik_provider_domain_module.py
```

Implement and test, one behavior at a time:

- exact name match;
- no match returns `None`;
- partial names are rejected;
- duplicate exact matches fail clearly;
- configurable list filter: `name` or `name__iexact`.

Checkpoint command:

```bash
python -m pytest tests/unit/plugins/module_utils/test_authentik_provider_domain_module.py -v
```

## Milestone 2: Provider CRUD behavior

Add and test:

- `desired_state()` using `MANAGED_FIELDS`;
- create dispatch using `REQUEST_CLASS` and `CREATE_ARGUMENT`;
- create-only validation using `CREATE_REQUIRED_FIELDS`;
- PATCH using `PATCHED_REQUEST_CLASS`, `PATCH_ARGUMENT`, and `current.pk`;
- delete using `current.pk`;
- sensitive-field removal using `SENSITIVE_FIELDS`.

Required configuration contract:

```python
API_PREFIX = None
NAME_FILTER = "name"
REQUEST_CLASS = None
PATCHED_REQUEST_CLASS = None
CREATE_ARGUMENT = None
PATCH_ARGUMENT = None
MANAGED_FIELDS = ()
CREATE_REQUIRED_FIELDS = ()
SENSITIVE_FIELDS = ()
```

Do not solve every secret-rotation case in this milestone. Redact secrets and document unresolved write-only comparison behavior.

## Milestone 3: Shared lookup base

The current `plugins/module_utils/authentik_lookup_module.py` is the home for reusable lookup behavior.

Add:

- Authentik client configuration;
- required connection-option validation;
- safe serialization of UUIDs and SDK objects;
- consistent `ApiException` to `AnsibleError` conversion;
- API client cleanup.

Do not refactor `lookup/users.py` as part of this milestone unless the provider lookup requires it.

## Milestone 4: Providers lookup plugin

Create:

```text
plugins/lookup/providers.py
tests/unit/plugins/lookup/test_providers.py
```

Implement in this order:

1. Retrieve by integer provider ID via `providers_all_retrieve(id=...)`.
2. List providers via `providers_all_list(...)`.
3. Support API filters: `search`, `application_isnull`, `backchannel`, `ordering`, `page`, and `page_size`.
4. Translate `application_isnull` to API keyword `application__isnull`.
5. Apply exact client-side name filtering.
6. Apply provider-type filtering using verified `component` or `meta_model_name` values.
7. Handle pagination before client-side filtering.

Suggested interface:

```yaml
- name: Find an OAuth2 provider
  ansible.builtin.debug:
    var: lookup(
      'charondb.authentik.providers',
      name='Example',
      provider_type='oauth2'
    )
```

## Milestone 5: First concrete module

Implement `provider.oauth2` first.

It validates:

- common provider CRUD;
- flow UUID fields;
- redirect URI structures;
- client credentials;
- API-generated defaults;
- secret redaction and idempotence behavior.

Do not add OAuth2-specific branches to the shared base. Configure differences through class attributes or keep them in the OAuth2 module.

## Milestone 6: Second concrete module

Implement `provider.microsoftentra` next.

It validates:

- create-required credentials;
- synchronization mappings and settings;
- another API request model;
- another sensitive-field set;
- whether the provider base is genuinely reusable.

Only after OAuth2 and Microsoft Entra work should the remaining provider modules be fanned out.

## Later provider modules

Suggested order:

1. `provider.ldap`
2. `provider.saml`
3. `provider.scim`
4. `provider.proxy`
5. `provider.radius`
6. `provider.rac`
7. `provider.wsfederation`
8. `provider.ssf`
9. `provider.googleworkspace`

Treat metadata import/export, preview endpoints, synchronization actions, and `used_by` as follow-up features rather than basic CRUD.

## Action group

Once the first concrete provider module exists, add a singular action group:

```yaml
action_groups:
  provider:
    - provider.oauth2
```

Usage:

```yaml
module_defaults:
  group/charondb.authentik.provider:
    server_url: https://authentik.example.com
    api_token: "{{ authentik_api_token }}"
    verify_ssl: true
```

Append modules to the group only when they actually exist.
