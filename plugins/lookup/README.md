# Authentik Lookup Plugins

Lookup plugins for retrieving Authentik resources.

## Connection options

All seven lookups resolve each connection setting independently, in order from
left to right. An explicit argument overrides the Ansible variable, which
overrides the controller environment or default.

| Lookup argument | Ansible variable | Environment or default |
|---|---|---|
| `server_url` | `authentik_server_url` | `AUTHENTIK_SERVER_URL` (required if omitted elsewhere) |
| `api_token` | `authentik_api_token` | `AUTHENTIK_API_TOKEN` (required if omitted elsewhere) |
| `verify_ssl` | `authentik_verify_ssl` | `true` |

Keep TLS verification enabled. Supply tokens through a protected controller
environment or encrypted variables. Avoid printing credentials or secrets.

In v0.2.0, `core.user` also reads the URL and token from the environment.
Existing explicit arguments continue to work. Connection variables may use
Jinja expressions, including references to Ansible Vault variables.

## Lookup Domains

Lookup plugins are organized by domain. See the domain-specific README for detailed plugin information and status:

| Domain | Description | Plugins |
|--------|-------------|---------|
| **[Core](core/README.md)** | Users, groups, applications | `user`, `group`, `application` |
| **[Admin](admin/README.md)** | Media files and tenant settings | `file`, `settings` |
| **[Providers](providers/README.md)** | OAuth2 providers and client secrets | `oauth2`, `oauth2_secret` |
| **[Policies](policies/README.md)** | Expression policies | `expression` |

Each domain has its own lookup status tracking. See the individual domain READMEs for complete lookup lists and implementation status.

## Selectors and results in v0.2.0

Use one positional term or its named equivalent. Supplying both, multiple
terms or a blank selector raises an error. The table describes results from
`lookup()`. Object lookups return a list even for a single match. An empty
list query returns `[]`. Direct retrieval can raise an API error for a missing ID.

| Lookup | Positional term | Behavior |
|---|---|---|
| `core.user` | Username (`username`) | Combines with user filters. Returns one page by default. |
| `core.group` | UUID (`group_uuid`) | Direct retrieval allows inclusion options. Lists fetch all pages by default. |
| `core.application` | Slug (`slug`) | Direct retrieval by slug. Lists fetch all pages by default. |
| `providers.oauth2` | Name (`name`) | Name combines with filters. Named `id` retrieves one provider. Lists return one page by default. |
| `providers.oauth2_secret` | Required exact name | Returns a single secret string. Protect the task with `no_log: true`. |
| `admin.file` | File name (`name`) | Exact name excludes `search`. Returns unpaginated metadata. |
| `admin.settings` | None | Returns a one-element list and preserves missing flags. |

For paginated lists, `page` and `page_size` start at 1. An explicit `page`
always selects one page. Otherwise `all_pages` controls traversal and
`page_size` controls each request. Direct retrieval by UUID, slug or ID
cannot be combined with list filters or page numbers.

Existing pagination defaults are unchanged. To migrate user lookups, remove
any previously ignored positional terms or use one as the username. User
results now include read-only fields such as `pk` and `uuid`. Compare the
fields you need if your playbooks previously compared whole dictionaries.
See the [pagination example](../../playbooks/lookup/pagination.yml).

## Lookup failures

An empty list is a valid result for a filter or file search. Direct group,
application and provider retrieval raises an error when the API returns 404.
A group reference must resolve to one group. The secret lookup requires exactly
one matching provider with an available secret. Invalid selectors and pagination
raise errors instead of falling back to an unfiltered query.

For API errors, the lookup reports its name and the HTTP status when available.
Check credentials and access for 401 or 403, and verify identifiers for 404.
SDK validation errors can contain entire records, so the lookup omits raw SDK
messages, response bodies and headers. A cleanup error does not replace the
original request failure.

Provider metadata excludes client secrets. Use the [dedicated secret lookup](providers/README.md#client-secret)
inside a task with `no_log: true` and `diff: false`. Protect any subsequent
tasks that consume the value. Ansible can display task arguments and source
lines independently of lookup error handling, so keep secrets out of playbook
source, task names, debug output and cached facts.

The [read-only error example](../../playbooks/lookup/error_handling.yml)
checks expected failures using Ansible rescue blocks.
