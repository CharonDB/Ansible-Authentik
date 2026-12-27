# OAuth2 provider lookups

Set `AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` on the controller, or
supply `authentik_server_url` and `authentik_api_token` as Ansible variables.

## Provider metadata

`charondb.authentik.providers.oauth2` returns a list of provider objects
without `client_secret`. An exact name or a search returns one API page.
Use `page` and `page_size` to request additional pages. An ID selects one
provider and cannot be combined with list filters.

```yaml
- name: Read OAuth2 providers
  ansible.builtin.set_fact:
    portal_providers: "{{ lookup('charondb.authentik.providers.oauth2', 'Portal') }}"
    public_providers: "{{ lookup('charondb.authentik.providers.oauth2', client_type='public') }}"
    selected_provider: "{{ lookup('charondb.authentik.providers.oauth2', id=42) | first }}"
```

See the [provider options](oauth2.yml) for all supported filters.

## Client secret

Use `charondb.authentik.providers.oauth2_secret` to read one provider's secret
by exact name without changing the provider. Set `AUTHENTIK_SERVER_URL` and
`AUTHENTIK_API_TOKEN` on the controller. The lookup also runs in check mode.

Use the value directly in a protected task. Set `no_log: true` and
`diff: false`, restrict the destination file permissions, and avoid debug
output and cached facts. See the [usage example](oauth2_secret.yml).
