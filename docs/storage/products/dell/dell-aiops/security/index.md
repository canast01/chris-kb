---
tags:
  - dell
  - security
description: "Dell AIOps security: roles, single sign-on, the Audit Log, hosting, and the Dell AIOps Collector's security settings."
---
# Dell AIOps Security

<div class="kb-summary">
Dell AIOps security: roles, single sign-on, the Audit Log, hosting, and the Dell AIOps Collector's security settings.

*Applies to: Dell AIOps*
</div>

```d2
direction: right

roles: "Roles" {shape: rectangle}
single_sign_on: "Single sign-on" {shape: rectangle}
audit_log: "Audit Log" {shape: rectangle}
data_and_hosting: "Data and hosting" {shape: rectangle}
dell_aiops_collector: "Dell AIOps Collector" {shape: rectangle}
security_checklist: "Security checklist" {shape: rectangle}

roles -> single_sign_on
single_sign_on -> audit_log
audit_log -> data_and_hosting
data_and_hosting -> dell_aiops_collector
dell_aiops_collector -> security_checklist
```

## Before you begin

- **Access:** the Dell AIOps Admin role for Identity Management, roles and the Audit Log; vCenter rights for the
  Collector VM
- **Change management:** security changes need approval in most environments; record the current state first

Sources: Dell white paper "Dell AIOps: A Detailed Review" (H15691) and the "Dell AIOps Collector Security
Configuration Guide".

---

## Roles

Every user needs the **Admin** or **Standard** role to use Dell AIOps. Without SSO groups, company administrators in
MyService360 get Admin and other users get Standard automatically.

| Role | What it gives |
|---|---|
| Admin | Administration, including Identity Management and the Audit Log |
| Standard | Standard access to the systems in the user's site access |
| DevOps | The Integrations page: webhooks and REST API credentials |
| Cybersecurity Admin, DevOps, Operator, Viewer | Cybersecurity features, from managing policies to view-only |
| Resource Operator | Remote management actions on PowerEdge servers |
| Advisor | Invited advisors (for example Dell or partner staff); not managed in Dell AIOps |
| APM Admin, APM Viewer | APM (Instana) access |

Admins must assign themselves any extra role they need. Give DevOps and the Cybersecurity roles only to the people
who need them.

## Single sign-on

In **Admin > Identity Management**, an administrator invites your identity provider (IdP) experts to become Dell
Identity Admins, who federate Dell with your IdP. With single sign-on enabled you can turn on **SSO groups**, which map
Dell AIOps roles (including Admin and Standard) to Active Directory groups.

## Audit Log

The **Audit Log** tracks activity in the Dell AIOps UI: time, action type, user, status and message. Only users with
the Admin role can see it. The paper doesn't describe exporting it or an API for it; check the current UI before you
plan SIEM forwarding.

## Data and hosting

- Dell AIOps runs on Dell Private Cloud, with a 4-hour disaster recovery SLO.
- Each customer has a separate portal and sees only their own environment; each user sees only the systems in their
  site access.
- Data comes from your systems through secure connect gateway (or Direct Connect for the Collector). For data
  location, retention and privacy terms, check Dell's privacy documentation and your contract.

## Dell AIOps Collector

The Collector is a vApp that reads vCenter (read-only user), Connectrix and PowerSwitch (non-privileged user).

- **Admin account:** change the default username and password on the **Security and Authentication** page
- **Active Directory:** optional; upload a certificate for secure AD traffic and use **Test Authentication**
- **Server certificate:** replace the auto-generated X.509 certificate with your own (.cer or .pem; the private key
  must not be encrypted); it takes effect after a restart
- **VM:** limit console access, restrict snapshot, clone and export, block ISO and USB mounting, and put the VM on a
  management network that reaches only what it needs
- **Autologin:** the Collector has a GRUB autologin option for Dell support. You can disable it, but Dell warns that
  the VM then can't be recovered if problems occur. Decide with your security team first
- **Updates:** new Collector versions are listed under **Manage > System Updates > Collector**; watch Dell security
  advisories (DSAs)

## Security checklist

- [ ] Single sign-on enabled; SSO groups mapped to AD groups if you want to control Admin and Standard yourself
- [ ] Admin role limited to named administrators
- [ ] DevOps and Cybersecurity roles given only where needed
- [ ] API client secrets in a secrets manager, never in scripts or repos; replaced before the one-year expiry
- [ ] Collector admin password changed, certificate replaced, VM access restricted
- [ ] Collector kept up to date; DSA notifications subscribed
- [ ] Audit Log reviewed regularly
- [ ] User accounts and Advisor access reviewed at least yearly
