# Providers Lookup Contract

Contract for `plugins/lookup/providers.py` and the reusable lookup support in `plugins/module_utils/authentik_lookup_module.py`.

## Purpose

Provide a read-only interface for discovering Authentik providers and retrieving provider IDs for use by other modules.

Lookup FQCN:

```text
charondb.authentik.providers
```

This is intentionally plural because it returns a list. State-changing modules use the separate singular namespace:

```text
charondb.authentik.provider.oauth2
charondb.authentik.provider.microsoftentra
```

## Files

```text
plugins/module_utils/authentik_lookup_module.py
plugins/lookup/providers.py
tests/unit/plugins/lookup/test_providers.py
```

## Shared lookup base contract

`AuthentikLookupModule` should own only behavior reusable by lookup plugins:

- read options using `set_options()`;
- validate `server_url` and `api_token`;
- construct Authentik SDK configuration;
- apply `verify_ssl`;
- create and close `ApiClient`;
- convert SDK objects and UUIDs into JSON-safe dictionaries;
- convert `ApiException` into `AnsibleError` without leaking credentials.

It must not contain provider query behavior.

## Providers lookup inputs

### Connection options

| Option | Type | Required | Default |
|---|---:|---:|---:|
| `server_url` | string | yes | variable fallback permitted |
| `api_token` | string | yes | variable fallback permitted; secret |
| `verify_ssl` | boolean | no | `true` |

### Query options

| Option | Type | Purpose |
|---|---:|---|
| `id` | integer | Retrieve one provider by primary key |
| `name` | string | Case-insensitive exact-name filter |
| `provider_type` | string | Filter by normalized provider type |
| `search` | string | API-supported search query |
| `application_isnull` | boolean | Filter providers by application assignment |
| `backchannel` | boolean | Include only or exclude backchannel providers |
| `ordering` | string | API ordering expression |
| `page` | integer | Explicit page |
| `page_size` | integer | Explicit page size |

`id` is mutually exclusive with list filters.

## API routing

### Retrieve by ID

When `id` is supplied:

```python
providers_all_retrieve(id=id)
```

Return a one-element list containing the serialized provider. Return errors as `AnsibleError`.

### List providers

Otherwise call:

```python
providers_all_list(
    application__isnull=...,
    backchannel=...,
    ordering=...,
    page=...,
    page_size=...,
    search=...,
)
```

Only pass options whose values are not `None`.

Translate the Ansible-friendly option:

```text
application_isnull
```

into the SDK keyword:

```text
application__isnull
```

## Client-side filters

The generic API does not expose exact `name` or normalized provider-type parameters.

### Name

Compare using:

```python
provider.name.casefold() == requested_name.casefold()
```

Do not accept partial matches as exact matches.

### Provider type

Filter using verified values from `component` or `meta_model_name`. Maintain an explicit normalization table, for example:

```python
PROVIDER_TYPES = {
    "oauth2": {...verified identifiers...},
    "microsoftentra": {...verified identifiers...},
    "ldap": {...verified identifiers...},
}
```

Do not infer type from display text. Verify identifiers against the installed Authentik version or integration fixture before adding them.

Unknown `provider_type` values must fail with a message listing supported values.

## Pagination contract

Client-side filtering must not silently inspect only the first page.

Rules:

1. If the caller explicitly supplies `page`, return that page only.
2. If `name` or `provider_type` requires client-side filtering and no explicit page is supplied, fetch all pages before filtering.
3. If no client-side filter is used, preserve the requested API pagination behavior.
4. Add a bounded safety limit if the SDK pagination format makes unbounded traversal possible.

Pagination tests should use at least two fake pages and place the expected match on the second page.

## Return contract

Always return the lookup-plugin list shape expected by Ansible:

```python
[providers]
```

where `providers` is a list of JSON-safe dictionaries.

No match returns:

```python
[[]]
```

Generic provider records may contain:

```text
pk
name
component
meta_model_name
authentication_flow
authorization_flow
invalidation_flow
property_mappings
assigned_application_slug
assigned_application_name
assigned_backchannel_application_slug
assigned_backchannel_application_name
```

The generic provider model should not expose type-specific credentials. Serialization must still be defensive.

## Examples

### List all providers

```yaml
- ansible.builtin.debug:
    var: lookup('charondb.authentik.providers')
```

### Exact provider name

```yaml
- ansible.builtin.debug:
    var: lookup(
      'charondb.authentik.providers',
      name='Example'
    )
```

### Provider type

```yaml
- ansible.builtin.debug:
    var: lookup(
      'charondb.authentik.providers',
      provider_type='oauth2'
    )
```

### Retrieve by ID

```yaml
- ansible.builtin.debug:
    var: lookup(
      'charondb.authentik.providers',
      id=42
    )
```

## Failure behavior

Raise `AnsibleError` for:

- missing connection values;
- invalid or conflicting options;
- unknown provider types;
- authentication or API errors;
- malformed API responses;
- pagination that cannot progress safely.

Never include `api_token` or provider credentials in an error.

## Non-goals

The first version does not provide:

- provider creation or modification;
- type-specific secret fields;
- metadata export;
- synchronization status;
- `used_by` traversal;
- flow or property-mapping resolution;
- provider-type discovery as a special query mode.

Provider-type discovery can later become a separate lookup:

```text
charondb.authentik.provider_types
```

## Unit-test order

Implement one RED → GREEN cycle at a time:

- [ ] connection option validation
- [ ] retrieve by ID
- [ ] list with no filters
- [ ] supported API filters
- [ ] `application_isnull` translation
- [ ] exact-name filtering
- [ ] case-insensitive exact-name filtering
- [ ] partial name rejected
- [ ] provider-type filtering
- [ ] unknown provider type fails
- [ ] second-page match is found
- [ ] explicit page is respected
- [ ] empty result returns `[[]]`
- [ ] UUID-safe serialization
- [ ] API exception becomes `AnsibleError`
- [ ] API client is closed
- [ ] token never appears in errors

## Definition of done

- Focused lookup tests pass.
- Existing lookup tests still pass.
- `ansible-doc -t lookup charondb.authentik.providers` renders.
- No credentials appear in examples, output, or errors.
- Pagination behavior is tested and documented.
- Integration against a real Authentik instance is complete or explicitly deferred.
