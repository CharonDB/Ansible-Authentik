# OAuth2 provider lookups

Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller, or
supply `authentik_server_url` and `authentik_api_token` as Ansible variables.

## Provider metadata

`charondb.authentik.providers.oauth2` returns a list of provider objects
without `client_secret`. A list query returns one API page by default.
Use `all_pages=true` to collect all matches, or `page` to select one page
even when automatic pagination is enabled. `page_size` controls the batch size. An ID selects one
provider and cannot be combined with list filters.

Set `provider_id` to the numeric ID of an existing OAuth2 provider in your inventory or playbook.

```yaml
- name: Read OAuth2 providers
  ansible.builtin.set_fact:
    portal_providers: "{{ lookup('charondb.authentik.providers.oauth2', 'Portal') }}"
    public_providers: "{{ lookup('charondb.authentik.providers.oauth2', client_type='public') }}"
    selected_provider: "{{ lookup('charondb.authentik.providers.oauth2', id=provider_id) | first }}"
  no_log: true
```

See the [provider options](oauth2.yml) for all supported filters.

## Client secret

Use `charondb.authentik.providers.oauth2_secret` to read one provider's secret
by exact name without changing the provider. Set `AUTHENTIK_SERVER_URL` and
`AUTHENTIK_API_TOKEN` on the controller. The lookup also runs in check mode.

Use the value directly in a protected task. Set `no_log: true` and
`diff: false`, restrict the destination file permissions, and avoid debug
output and cached facts. See the [usage example](oauth2_secret.yml).
