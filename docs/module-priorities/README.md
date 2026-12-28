# Module Priority Index

Each module has its own reviewable priority file. Priority numbers are global and appear at the start of every filename.

## Usage

1. Select the lowest-numbered module that is not blocked by dependencies.
2. Open its priority file.
3. Create and approve its Stage 0 contract.
4. Dispatch implementation using [`../agent-workflow/README.md`](../agent-workflow/README.md).
5. Update the module file's status after its PR merges.

Impact and work are comparative planning estimates, not delivery promises. Proposed FQCNs remain subject to Stage 0 review.

The original planning files retain historical names and status estimates.
Use the [resource index](../../plugins/modules/README.md) for implemented modules.

## P0

| Priority | Module | Impact | Work | Status |
|---:|---|---|---|---|
| 01 | [`core.user`](01-core-user.md) | Very high | Small | Existing — stabilize |
| 02 | [`core.group`](02-core-group.md) | Very high | Small | Existing — stabilize |
| 03 | [`managed.blueprint`](03-managed-blueprint.md) | Very high | Medium | Planned |
| 04 | [`core.application`](04-core-application.md) | Very high | Medium | Existing — stabilize |
| 05 | [`property_mapping.provider_scope`](05-property-mapping-provider-scope.md) | High | Medium | Planned |
| 06 | [`crypto.certificate_key_pair`](06-crypto-certificate-key-pair.md) | High | Medium | Planned |
| 07 | [`providers.oauth2`](07-provider-oauth2.md) | Very high | Large | Existing — stabilize |

## P1

| Priority | Module | Impact | Work | Status |
|---:|---|---|---|---|
| 08 | [`policy.expression`](08-policy-expression.md) | Very high | Medium | Planned |
| 09 | [`policy.binding`](09-policy-binding.md) | Very high | Large | Planned |
| 10 | [`flow.flow`](10-flow-flow.md) | Very high | Medium | Planned |
| 11 | [`flow.stage_binding`](11-flow-stage-binding.md) | Very high | Large | Planned |
| 12 | [`stage.identification`](12-stage-identification.md) | High | Medium | Planned |
| 13 | [`stage.password`](13-stage-password.md) | High | Medium | Planned |
| 14 | [`stage.authenticator_validate`](14-stage-authenticator-validate.md) | High | Large | Planned |
| 15 | [`stage.user_login`](15-stage-user-login.md) | High | Medium | Planned |
| 16 | [`stage.user_write`](16-stage-user-write.md) | High | Medium | Planned |
| 17 | [`provider.proxy`](17-provider-proxy.md) | Very high | Large | Planned |
| 18 | [`outpost.instance`](18-outpost-instance.md) | High | Large | Planned |
| 19 | [`outpost.service_connection_docker`](19-outpost-service-connection-docker.md) | High | Medium | Planned |
| 20 | [`outpost.service_connection_kubernetes`](20-outpost-service-connection-kubernetes.md) | High | Large | Planned |
| 21 | [`provider.saml`](21-provider-saml.md) | High | Large | Planned |
| 22 | [`core.application_entitlement`](22-core-application-entitlement.md) | High | Medium | Planned |
| 23 | [`rbac.role`](23-rbac-role.md) | High | Medium | Planned |

## P2

| Priority | Module | Impact | Work | Status |
|---:|---|---|---|---|
| 24 | [`source.oauth`](24-source-oauth.md) | Very high | Large | Planned |
| 25 | [`property_mapping.source_oauth`](25-property-mapping-source-oauth.md) | High | Medium | Planned |
| 26 | [`source.ldap`](26-source-ldap.md) | Very high | Large | Planned |
| 27 | [`property_mapping.source_ldap`](27-property-mapping-source-ldap.md) | High | Medium | Planned |
| 28 | [`source.saml`](28-source-saml.md) | High | Large | Planned |
| 29 | [`property_mapping.source_saml`](29-property-mapping-source-saml.md) | High | Medium | Planned |
| 30 | [`source.scim`](30-source-scim.md) | High | Medium | Planned |
| 31 | [`property_mapping.source_scim`](31-property-mapping-source-scim.md) | Medium | Medium | Planned |
| 32 | [`provider.scim`](32-provider-scim.md) | High | Large | Planned |
| 33 | [`provider.ldap`](33-provider-ldap.md) | Medium | Medium | Planned |
| 34 | [`provider.radius`](34-provider-radius.md) | Medium | Large | Planned |

## P3

| Priority | Module | Impact | Work | Status |
|---:|---|---|---|---|
| 35 | [`policy.password`](35-policy-password.md) | High | Medium | Planned |
| 36 | [`policy.reputation`](36-policy-reputation.md) | Medium | Medium | Planned |
| 37 | [`policy.event_matcher`](37-policy-event-matcher.md) | Medium | Medium | Planned |
| 38 | [`event.transport`](38-event-transport.md) | Medium | Medium | Planned |
| 39 | [`event.rule`](39-event-rule.md) | Medium | Large | Planned |
| 40 | [`rbac.initial_permission`](40-rbac-initial-permission.md) | Medium | Large | Planned |
| 41 | [`core.brand`](41-core-brand.md) | Medium | Medium | Planned |
| 42 | [`tenant.tenant`](42-tenant-tenant.md) | Medium | Large | Planned |
| 43 | [`tenant.domain`](43-tenant-domain.md) | Medium | Medium | Planned |
| 44 | [`core.token`](44-core-token.md) | Medium | Medium | Planned |
| 45 | [`stage.prompt`](45-stage-prompt.md) | High | Large | Planned |
| 46 | [`stage.prompt_field`](46-stage-prompt-field.md) | High | Medium | Planned |
| 47 | [`stage.email`](47-stage-email.md) | Medium | Medium | Planned |
| 48 | [`stage.consent`](48-stage-consent.md) | Medium | Small | Planned |
| 49 | [`stage.source`](49-stage-source.md) | Medium | Medium | Planned |

## P4

| Priority | Module | Impact | Work | Status |
|---:|---|---|---|---|
| 50 | [`provider.microsoftentra`](50-provider-microsoftentra.md) | Medium | Medium | Planned — enterprise |
| 51 | [`provider.googleworkspace`](51-provider-googleworkspace.md) | Medium | Large | Planned — enterprise |
| 52 | [`provider.rac`](52-provider-rac.md) | Low–medium | Large | Planned |
| 53 | [`provider.wsfederation`](53-provider-wsfederation.md) | Low | Large | Planned |
| 54 | [`provider.ssf`](54-provider-ssf.md) | Low | Medium | Planned — enterprise |
| 55 | [`stage.authenticator_totp`](55-stage-authenticator-totp.md) | Medium | Medium | Planned |
| 56 | [`stage.authenticator_webauthn`](56-stage-authenticator-webauthn.md) | High | Large | Planned |
| 57 | [`stage.authenticator_email`](57-stage-authenticator-email.md) | Medium | Medium | Planned |
| 58 | [`stage.authenticator_static`](58-stage-authenticator-static.md) | Medium | Small | Planned |
| 59 | [`stage.authenticator_sms`](59-stage-authenticator-sms.md) | Low–medium | Large | Planned |
| 60 | [`stage.authenticator_duo`](60-stage-authenticator-duo.md) | Low–medium | Large | Planned |
| 61 | [`stage.mtls`](61-stage-mtls.md) | Low–medium | Large | Planned — enterprise |
| 62 | [`stage.endpoints`](62-stage-endpoints.md) | Low | Large | Planned — enterprise/preview |
| 63 | [`source.kerberos`](63-source-kerberos.md) | Low–medium | Large | Planned |
| 64 | [`source.plex`](64-source-plex.md) | Low | Medium | Planned |
| 65 | [`source.telegram`](65-source-telegram.md) | Low | Medium | Planned |
| 66 | [`endpoint.agent_connector`](66-endpoint-agent-connector.md) | Low | Large | Deferred — enterprise/preview |
| 67 | [`endpoint.agent_enrollment_token`](67-endpoint-agent-enrollment-token.md) | Low | Medium | Deferred — enterprise/preview |
| 68 | [`endpoint.device_access_group`](68-endpoint-device-access-group.md) | Low | Medium | Deferred — enterprise/preview |
| 69 | [`endpoint.fleet_connector`](69-endpoint-fleet-connector.md) | Low | Large | Deferred — enterprise/preview |
