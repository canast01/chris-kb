---
tags:
  - dell
  - security
description: "Dell AIOps security: roles, single sign-on, the Audit Log, hosting, and the Dell AIOps Collector's security settings."
---
# Dell AIOps Security

<div class="kb-summary">
Who can do what in Dell AIOps, how people and tools sign in, how the data is protected, and how to secure the Collector.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
i: "Your sign-in system (SSO)"
g: "Active Directory groups"
r: "Roles in Dell AIOps"
s: "Site access: which systems you see"
d: "Data in Dell AIOps" {shape: cloud}
l: "Audit Log: only Admin can see it"
i -> g -> r -> s -> d
r -> l
```

## Before you begin

- **Access:** the Dell AIOps Admin role for Identity Management, roles and the Audit Log; vCenter rights for the
  Collector VM
- **Change management:** security changes need approval in most environments; record the current state first

Sources: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026) and the "Dell AIOps Collector Security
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

People with the Advisor role also get Cybersecurity Viewer. If someone is in several SSO groups, they get the roles of **all** of them. Admins must assign themselves any extra role they need. Give DevOps and the Cybersecurity roles only to the people
who need them.

## Single sign-on

In **Admin > Identity Management**, an administrator invites your identity provider (IdP) experts to become Dell
Identity Admins, who federate Dell with your IdP. With single sign-on enabled you can turn on **SSO groups**, which map
Dell AIOps roles (including Admin and Standard) to Active Directory groups.

**MFA:** Dell AIOps supports multi-factor sign-in. With single sign-on, set it up in your own identity provider. Require it for everyone who can sign in, and for Dell accounts that don't use single sign-on.

## API keys

- A user with the DevOps role creates keys on the **Integrations** page. The API only reads, but the data still shows how your storage is built, so protect the keys
- Use **one key for each tool**, keep the secret in a vault, and replace it before its one-year limit. [How to replace a key](../lifecycle/index.md#replace-an-api-key)
- If a key may have leaked, delete it straight away, then make a new one

## Dell's access

- **Dell Customer Support** can be allowed or blocked, for a whole site or a single system, in **Admin > Settings > Customer Support**
- **Advisors** are Dell or partner staff you've invited. Check the list at least once a year
- **Remote support sessions** go through the gateway, not Dell AIOps. Use Policy Manager if you want to approve each one

## Audit Log

The **Audit Log** tracks activity in the Dell AIOps UI: time, action type, user, status and message. Only users with
the Admin role can see it. The paper doesn't describe exporting it or an API for it; check the current UI before you
plan SIEM forwarding.

## Data and hosting

- Dell AIOps runs on Dell Private Cloud, with a 4-hour disaster recovery SLO.
- Each customer has a separate portal and sees only their own environment; each user sees only the systems in their
  site access.
- Data on its way to Dell is protected with **TLS**, through the gateway or a direct connection.
- Dell names ISO 27001, the NIST security and privacy controls, the CSA Cloud Control Matrix and SOC 2 Type 2.
- History is kept for up to 2 years. See [how long data is kept](../architecture/how-it-works.md#how-long-data-is-kept).
- **Not in the paper:** where your data is stored, how it's encrypted on disk, and the exact list of what is collected. The
  old CloudIQ page made promises about these that we couldn't confirm. Ask Dell for the *Dell AIOps Security* white paper,
  and check your contract.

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

- [ ] Multi-factor sign-in required for everyone
- [ ] Single sign-on enabled; SSO groups mapped to AD groups if you want to control Admin and Standard yourself
- [ ] Admin role limited to named administrators
- [ ] DevOps and Cybersecurity roles given only where needed
- [ ] API client secrets in a secrets manager, never in scripts or repos; replaced before the one-year expiry
- [ ] Collector admin password changed, certificate replaced, VM access restricted
- [ ] Collector kept up to date; DSA notifications subscribed
- [ ] Dell Customer Support access set the way your company wants it
- [ ] Audit Log reviewed every month
- [ ] User accounts and Advisor access reviewed at least yearly
