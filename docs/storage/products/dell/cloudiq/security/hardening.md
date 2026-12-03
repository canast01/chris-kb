---
tags:
  - dell
  - security
description: "CloudIQ hardening: audit log retention policy, MFA enforcement for admin accounts, IP allowlist configuration, and SIEM integration via syslog or REST API."
---
# CloudIQ — Hardening

<div class="kb-summary">
CloudIQ hardening: audit log retention policy, MFA enforcement for admin accounts, IP allowlist configuration, and SIEM integration via syslog or REST API.

*Applies to: CloudIQ*
</div>
![CloudIQ — Hardening](../../../../../assets/storage-dell-cloudiq-security-hardening.svg)

> Part of the [CloudIQ](../index.md) reference.

---

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Audit Log

The **Audit Log** (Admin menu) tracks activities performed in the CloudIQ UI: the time, the type of action, the user who started it, the status and a status message. Only users with the Admin role can see it (Dell white paper H15691). The paper doesn't describe exporting the Audit Log or reading it through the API, so check the current UI and Dell's API reference before you plan SIEM ingestion.

## Security Baseline

- Enforce MFA for all non-federated Dell accounts with CloudIQ access
- Set up single sign-on with your corporate identity provider where one is available (**Admin > Identity Management**)
- Give the Admin role only to named individuals. Without SSO groups, Admin and Standard follow the user's company admin status in MyService360; with SSO groups enabled you assign them yourself
- Use a dedicated API service account per integration — do not share credentials between integrations
- Rotate API client secrets every 90 days and store in a secrets vault
- Review the Audit Log monthly for unexpected changes made in the UI

---

## See also

- [Cloudiq — Authentication](../authentication/)
- [Cloudiq — Access Control](../access-control/)
- [Cloudiq — Encryption](../encryption/)
