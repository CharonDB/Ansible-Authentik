# Core Groups Lookup — Resource Contract

> **Historical design.** See the [implemented group lookup](../../plugins/lookup/core/group.yml)
> for current options. The plugin is `charondb.authentik.core.group` and also supports
> retrieval by UUID. Setting `page_size` alone controls the batch size while traversal
> continues. Use `page` or `all_pages=false` to request a single page.

Stage 0 contract for `charondb.authentik.groups`. Scope: lookup only (Stage 1+ may implement). Do not implement code in Stage 0.

Evidence inspection: `.venv/Lib/site-packages/authentik_client/api/core_api.py::core_groups_list` (SDK 2026.2.3), `models/group.py`, `models/paginated_group_list.py`, `models/pagination.py`. Command: `grep -n "def core_groups_list" -A 40 .venv/Lib/site-packages/authentik_client/api/core_api.py`.

## Contract table

| Item | Decision |
|---|---|
| FQCN | `charondb.authentik.groups` |
| File | `plugins/lookup/groups.py` |
| Identity | `pk` (UUID) and `num_pk` (int), plus `name` (str). `pk` is the lookup key; `name` is display/filter only |
| API class | `CoreApi` (cached_property on `AuthentikClient`) |
| List method/filter | `CoreApi.core_groups_list(...)` |
| Create/Patch/Delete | **Not in scope** — lookup only |
| SDK models | `Group`, `PaginatedGroupList`, `Pagination` |
| Create-required fields | N/A (lookup only) |
| Managed/read fields | `pk`, `num_pk`, `name`, `is_superuser`, `parents`, `parents_obj`, `users`, `users_obj`, `attributes`, `roles`, `roles_obj`, `inherited_roles_obj`, `children`, `children_obj` |
| Sensitive fields | **None.** Groups carry no secrets |
| Normalization | UUIDs kept as strings; lists of UUIDs as lists; `attributes` passed through as JSON dict; no datetime/duration semantics in v1 |
| Non-goals | CRUD; users lookup refactor; role lookup; client-side exact-name filtering; groups source-connection modules |

## Supported filters (pass-through to `core_groups_list`)

| Option | Type | Notes |
|---|---|---|
| `name` | str | Exact name filter (server-side; do not client-side filter) |
| `search` | str | Free-text search across fields |
| `attributes` | str | Attributes filter (JSON/CSV string per API) |
| `ordering` | str | Server-side ordering |
| `page` / `page_size` | int | Optional explicit pagination controls (see below) |
| `is_superuser` | bool | Filter by superuser status |
| `include_children` | bool | Include children in response |
| `include_parents` | bool | Include parents in response |
| `include_inherited_roles` | bool | Include inherited roles |
| `include_users` | bool | Include users |
| `members_by_pk` | list[int] | Filter by member integer pks |
| `members_by_username` | list[str] | Filter by member usernames |

Anything not listed (e.g. CRUD, `members_by_*` advanced forms) is a non-goal.

## Pagination

- With neither `page` nor `page_size` configured, the lookup auto-paginates from page 1 through `response.pagination.total_pages` and returns every group matching the configured filters.
- If `page` and/or `page_size` is configured, explicit pagination applies: both configured values are passed to one `core_groups_list` request and only that response page is returned. `page_size` without `page` therefore limits the default first page; `page` without `page_size` uses the API's default page size.
- During automatic traversal, each `response.results` list is appended in API order. `pagination` exposes `next`, `previous`, `count`, `current`, `total_pages`, `start_index`, `end_index`; pagination metadata and `autocomplete` are not returned to the user in v1.

## Exact-name behavior

- `name` is passed through to the API as-is; filtering is server-side and the contract guarantees no exact-match guarantee beyond the API's semantics.
- If Stage 2 needs exact-name semantics, verify against a live Authentik instance before contracting; do not guess.

## Return shape

- Lookup returns `[list_of_dict]` (Ansible `LookupBase` contract).
- Each dict is a JSON-safe serialization of a `Group`: `pk`, `num_pk`, `name`, `is_superuser`, plus the managed fields present in the response, dumped with `json.dumps(default=str)` semantics (UUIDs as strings).
- Identity fields are included even though the SDK's `to_dict()` excludes them.
- Empty result set → `[[]]`.

## Connection options

Same shape as the existing `users` lookup (`plugins/lookup/users.py`):

| Option | Type | Required |
|---|---|---|
| `server_url` | str | yes (`authentik_server_url`) |
| `api_token` | str | yes (`authentik_api_token`) |
| `verify_ssl` | bool | no, default `true` (`authentik_verify_ssl`) |

Use the existing `AuthentikClient` wrapper (`plugins/module_utils/authentik_client.py`) rather than re-implementing config. `AuthentikClient.core` exposes the `CoreApi`.

## Errors

- Missing `server_url`/`api_token` → `AnsibleError` with a clear message (no token/credential leakage).
- `authentik_client` import failure → `AnsibleError` naming the library.
- `ApiException` → `AnsibleError("Authentik API error: ...")` (message safe; no token material).
- Other exceptions → `AnsibleError("Failed to query Authentik groups: ...")`.

## Cleanup

- `AuthentikClient` context-managed; `close()` on success and failure (guarded `hasattr(self.api_client, "close")` per existing wrapper).
- No manual pool teardown beyond the wrapper.

## Test matrix

| Scenario | Expected |
|---|---|
| `server_url`/`api_token` missing | `AnsibleError` |
| happy path (mocked SDK) | `[list_of_dict]` with `pk`/`name` |
| empty page | `[[]]` |
| API exception | `AnsibleError` without token leakage |
| `verify_ssl=false` | forwarded to `Configuration` |
| filter params passed through | forwarded verbatim to `core_groups_list` |
| no explicit pagination | every matching group returned once, in API order |
| `page` only | requested page returned using the API's default page size |
| `page_size` only | first page returned with the requested size |
| `page` and `page_size` | requested page returned with the requested size |

## Unresolved decisions

- Exact-match semantics of `name` and `search` against the live API (defer to Stage 2 live check; contract states pass-through only).
- Whether to surface `pagination` metadata to the user (v1: no).
- Whether `members_by_username` should require the limit documented by the SDK (150 chars / format) — passes through with the API's own validation.

## Scope guard

Stage 0 is docs-only. No production code, no tests, no CRUD scaffolding land in this PR.
