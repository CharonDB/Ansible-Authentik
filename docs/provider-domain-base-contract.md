# Provider Domain Base Contract

Contract for `plugins/module_utils/authentik_provider_domain_module.py`.

## Purpose

`AuthentikProviderDomainModule` owns behavior shared by concrete provider CRUD modules such as:

```text
provider.oauth2
provider.microsoftentra
provider.ldap
```

It must remain provider-type agnostic. Concrete modules supply their endpoint, generated request models, fields, and documentation.

## Inheritance

```python
class AuthentikProviderDomainModule(AuthentikBaseModule):
    ...
```

The existing `AuthentikBaseModule` continues to own:

- Ansible module construction;
- Authentik client construction and cleanup;
- `state: present/absent` orchestration;
- check mode;
- common diff behavior;
- JSON-safe serialization;
- `exit_json` and `fail_json` handling.

## Required subclass configuration

```python
RESOURCE_NAME = "provider"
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

### Attribute meanings

| Attribute | Meaning |
|---|---|
| `API_PREFIX` | Generated API method prefix, such as `providers_oauth2` |
| `NAME_FILTER` | List keyword used to find a provider: `name` or `name__iexact` |
| `REQUEST_CLASS` | Generated create-request class |
| `PATCHED_REQUEST_CLASS` | Generated partial-update request class |
| `CREATE_ARGUMENT` | Keyword expected by the generated create method |
| `PATCH_ARGUMENT` | Keyword expected by the generated partial-update method |
| `MANAGED_FIELDS` | Fields included in desired state when supplied |
| `CREATE_REQUIRED_FIELDS` | Fields required only when a new resource must be created |
| `SENSITIVE_FIELDS` | Fields removed from returned data and protected from logs |

## Public behavior

### `get_resource()`

1. Resolve `<API_PREFIX>_list` from `self.client.providers`.
2. Call it with `{NAME_FILTER: params["name"]}`.
3. Perform a case-insensitive exact-name comparison on returned records.
4. Return `None` when no exact match exists.
5. Fail clearly when more than one exact match exists.
6. Return the single exact match otherwise.

API filtering alone is not considered sufficient because some endpoints use broad or case-insensitive filters.

### `desired_state()`

Return only managed fields whose values are not `None`:

```python
{
    field: self.params[field]
    for field in self.MANAGED_FIELDS
    if self.params.get(field) is not None
}
```

A field omitted by the user must not normally overwrite an existing API value.

### `create_resource()`

1. Check `CREATE_REQUIRED_FIELDS`.
2. Report all missing fields in one actionable error.
3. Construct `REQUEST_CLASS(**desired_state())`.
4. Resolve `<API_PREFIX>_create`.
5. Call it using `{CREATE_ARGUMENT: request}`.
6. Return the created SDK object.

Create-required fields are checked here instead of being globally required by Ansible. This allows partial updates of existing resources.

### `update_resource(current, changes)`

1. Construct `PATCHED_REQUEST_CLASS(**changes)`.
2. Resolve `<API_PREFIX>_partial_update`.
3. Call it with `id=current.pk` and `{PATCH_ARGUMENT: request}`.
4. Return the updated SDK object.

### `delete_resource(current)`

Resolve `<API_PREFIX>_destroy` and call it with:

```python
id=current.pk
```

### `serialize(resource)`

1. Delegate to `AuthentikBaseModule.serialize()`.
2. Remove every key listed in `SENSITIVE_FIELDS`.
3. Return the sanitized result.

Sensitive values must never appear in module output, diffs, warnings, or exception messages.

## Secret contract

Initial behavior:

- concrete arguments use `no_log=True`;
- serialized output removes sensitive fields;
- secret values are supplied during creation when present;
- secrets are not assumed to be readable from the API;
- secret-update semantics are deferred until verified against a real endpoint.

A future secret policy may support:

```text
on_create
always
when_changed
```

`when_changed` is only valid if Authentik returns the exact current value.

## Failure behavior

The base must fail clearly when:

- required class configuration is missing;
- create-required fields are absent;
- multiple exact matches exist;
- an SDK request cannot be constructed;
- the generated API method does not exist.

Error messages may name fields and methods, but must not include sensitive values.

## Non-goals

The first version does not own:

- flow name-to-UUID resolution;
- property-mapping resolution;
- outpost assignment;
- metadata import/export;
- synchronization actions;
- preview endpoints;
- provider-specific validation;
- generic secret rotation.

## Unit-test order

Implement one RED → GREEN cycle at a time:

- [ ] exact lookup match
- [ ] no lookup match
- [ ] partial match rejected
- [ ] duplicate exact matches fail
- [ ] `name__iexact` configuration
- [ ] desired state includes supplied managed fields
- [ ] desired state omits `None`
- [ ] create dispatch
- [ ] create-required validation
- [ ] partial-update dispatch with `current.pk`
- [ ] delete dispatch with `current.pk`
- [ ] sensitive-field redaction
- [ ] check-mode create through `AuthentikBaseModule`
- [ ] check-mode update through `AuthentikBaseModule`
- [ ] unchanged resource returns `changed=False`

## First concrete validation

Validate the contract with `provider.oauth2`. Then validate it again with `provider.microsoftentra` before implementing the remaining provider types.
