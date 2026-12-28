# OAuth2 provider module unit tests

[TestOAuth2Provider](test_oauth2.py) exercises the `charondb.authentik.providers.oauth2`
resource module with mocked SDK responses. The suite covers lifecycle operations,
check mode, flow resolution, redirect URI idempotency, default redaction and
explicit secret retrieval. It also checks error paths for sensitive data.

From the collection root with development dependencies installed, run

```bash
.venv/bin/pytest tests/unit/plugins/modules/providers/oauth2 -v
.venv/bin/pytest tests/unit/plugins/lookup/providers -v
```

The second command tests the separate metadata and secret lookup plugins.
See the [integration target](../../../../../integration/targets/providers_oauth2/README.md)
for checks that write to a development server.
