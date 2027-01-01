# Resource modules

All six resource modules have unit tests. The domain READMEs link to each
test suite and describe known limitations.

| Domain | Modules |
| --- | --- |
| [Admin](admin/README.md) | `admin.file`, `admin.settings` |
| [Core](core/README.md) | `core.user`, `core.group`, `core.application` |
| [Providers](providers/README.md) | `providers.oauth2` |
| [Policies](policies/README.md) | `policies.expression` |

Run all resource module tests from the collection root with the development
dependencies installed in `.venv`.

```bash
.venv/bin/pytest tests/unit/plugins/modules -rx
```

Unit tests use mocked API responses. Live integration tests require a
development Authentik instance.
