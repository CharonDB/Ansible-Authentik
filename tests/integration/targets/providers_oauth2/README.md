# OAuth2 provider integration tests

This target writes to a development Authentik instance using
`charondb.authentik.providers.oauth2`. Reserve the names `Test OAuth2 Provider`
and `OAuth2 Provider with URIs` before running it. The [cleanup tasks](tasks/cleanup.yml)
delete both names even after a failure and ignore cleanup errors. Use an
isolated instance and verify removal afterwards.

From the collection root, activate the development environment and export
`AUTHENTIK_SERVER_URL` and `AUTHENTIK_API_TOKEN` as described in the
[development guide](../../../../README.md#development). The target falls back
to local development credentials when the variables are absent.

```bash
ansible-test integration providers_oauth2 --local
```

The [task list](tasks/main.yml) covers creation, updates, check mode, deletion
and redirect URI validation. For a separate lookup check with a unique
temporary provider, run the [secret playbook](../../../../playbooks/lookup/oauth2_secret.yml).
