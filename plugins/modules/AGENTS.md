# Ansible modules

## Project scope

Ansible modules for use in playbooks. Check `requirements.txt` for the pinned SDK version when adding or changing API calls.

### Module domains

| Domain | Description | Modules |
|--------|-------------|---------|
| **admin** | Administrative configuration | `file`, `settings` |
| **core** | Users, groups, applications | `user`, `group`, `application` |
| **flows** | Authentication flows | _(none yet)_ |
| **providers** | OAuth2, SAML, LDAP | `oauth2` |

## Implementation

- Place resource modules under the corresponding API domain. Follow
  `core/group.py` and `core/user.py` for the standard resource lifecycle.
- Use `AuthentikBaseModule` for connection arguments, check mode, and result
  handling. Keep API calls and resource-specific comparisons in the module.
- Compare identifiers exactly when an API list endpoint returns partial
  matches. For updates, compare the requested fields and send only changes.
- Preserve existing module arguments and return keys used by playbooks.

## Documentation

- Keep each module's adjacent YAML documentation aligned with its argument
  spec, including defaults, choices, and return values.
- Use the full collection name in examples, such as
  `charondb.authentik.core.group`.
