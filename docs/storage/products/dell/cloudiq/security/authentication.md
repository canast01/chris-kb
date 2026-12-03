---
tags:
  - dell
  - security
description: "Authentication reference covering API Authentication, Related Reference."
---
# CloudIQ — Authentication

<div class="kb-summary">
Authentication reference covering API Authentication, Related Reference.

*Applies to: CloudIQ*
</div>
![CloudIQ — Authentication](../../../../../assets/storage-dell-cloudiq-security-authentication.svg)

> Part of the [CloudIQ](../index.md) reference.

---

CloudIQ uses Dell account-based authentication for portal access. Accounts are managed at [https://www.dell.com/account](https://www.dell.com/account).

- **SSO/Federation**: in **Admin > Identity Management**, an administrator invites your identity provider (IdP) experts to become Dell Identity Admins, who federate Dell with your IdP. With single sign-on enabled you can use SSO groups that map CloudIQ roles to Active Directory groups (Dell white paper H15691).
- **MFA**: Enforce multi-factor authentication on all Dell accounts that have access to CloudIQ. For federated accounts, MFA enforcement is managed by your IdP. For non-federated Dell accounts, enable MFA in **My Dell Account** settings.
- **Session management**: CloudIQ sessions have a fixed idle timeout; users are required to re-authenticate after inactivity.

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## API Authentication

API client credentials (client ID and client secret) provide programmatic access with the same permissions as the user account that created them.

Best practices:

- **Rotate client secrets every 90 days**. Create the new credential before deleting the old one to avoid automation downtime.
- **Store secrets in a vault**: use CyberArk, HashiCorp Vault, AWS Secrets Manager, or equivalent. Never store client secrets in plaintext configuration files, scripts, or version control.
- **Use separate credentials per integration**: create one client credential per integration (Splunk, Grafana, ServiceNow, etc.) so that a compromised credential can be revoked without affecting other integrations.
- **Scope by use case**: access tokens derived from client credentials inherit the role of the creating account. Create API accounts with the minimum required role (typically Viewer for monitoring integrations).
- **Monitor credential usage**: review the CloudIQ audit log for API calls made with each credential to detect unusual access patterns.
---

## Related Reference

- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

---

## See also

- [Cloudiq — Access Control](../access-control/)
- [Cloudiq — Hardening](../hardening/)
- [Cloudiq — Encryption](../encryption/)
