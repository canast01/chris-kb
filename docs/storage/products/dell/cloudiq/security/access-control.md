---
tags:
  - dell
  - security
description: "CloudIQ role-based access control — user management, RBAC configuration, and access policy enforcement."
---
# CloudIQ — Access Control

<div class="kb-summary">
CloudIQ role-based access control — user management, RBAC configuration, and access policy enforcement.

*Applies to: CloudIQ*
</div>
![CloudIQ — Access Control](../../../../../assets/storage-dell-cloudiq-security-access-control.svg)

> Part of the [CloudIQ](../index.md) reference.

---

CloudIQ provides role-based access control to limit what each user can view and modify.

| Role | What it gives |
|---|---|
| Admin | Administration, including Identity Management. Company Administrators get it automatically unless SSO Groups are enabled |
| Standard | Standard access. Other users get it automatically unless SSO Groups are enabled |
| DevOps | The Integrations page: webhooks and REST API credentials |
| Cybersecurity Admin, DevOps, Operator, Viewer | Cybersecurity features, from managing policies (Admin) to view-only (Viewer) |
| Resource Operator | Remote management of PowerEdge servers |
| Advisor | Given to invited advisors; not managed in CloudIQ |
| APM Admin, APM Viewer | APM (Instana) access |

A user needs the Admin or the Standard role to use CloudIQ at all. Admins must assign themselves any extra role they
need (Dell white paper H15691).

Assign roles to SSO groups in **Admin > Identity Management** (Manage Assignments). Give the DevOps and Cybersecurity roles only to the people who need them.

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Cloudiq — Authentication](../authentication/)
- [Cloudiq — Hardening](../hardening/)
- [Cloudiq — Encryption](../encryption/)
