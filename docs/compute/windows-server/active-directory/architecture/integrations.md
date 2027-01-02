---
tags:
  - architecture
  - windows
description: "Connect other systems to Active Directory: Entra ID, vCenter, NSX, Linux, network devices, CyberArk and a SIEM, with LDAPS and safe accounts."
---
# Active Directory Integration

<div class="kb-summary">
Connect other systems to Active Directory, safely.

*Applies to: Active Directory on Windows Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Active Directory"
c: "Microsoft Entra ID"
l: "vCenter, NSX,\nCyberArk"
x: "Linux"
a -> c: "sync"
a -> l: "LDAPS 636"
a -> x: "Kerberos"
```
## Which Way for Which System?

| System | Way | More |
|---|---|---|
| Microsoft Entra ID | Cloud Sync or Connect Sync | [below](#microsoft-entra-id) |
| vCenter | a login service (preferred in 9.x), or AD over LDAPS | [below](#vcenter) |
| NSX | AD over LDAPS | [below](#nsx) |
| Linux | SSSD and `realm join` | [below](#linux) |
| Switches | RADIUS with Windows NPS. NPS can't do TACACS+ | |
| CyberArk, Venafi and others | LDAPS, and groups for the rights | [LDAP Integration](../../../../security/ldap-integration/index.md) |
| SIEM such as Splunk | an agent on each domain controller | [below](#siem) |

## Three Rules for All

**1. LDAPS, not plain LDAP.** Plain LDAP on port 389 can send passwords in clear text. And new domains on Windows Server 2025 refuse unsigned LDAP.

**2. The account can only read.** It doesn't need to be an admin. One account per system, with a long password from the password safe. Never *Domain Admins*.

**3. Two domain controllers.** With only one address, nobody can sign in while it restarts.

**And always keep a local emergency account** on the other system. AD can be down too.

## Test LDAPS First

From the system that wants to connect:

```bash
openssl s_client -connect dc01.corp.example.com:636 -CAfile corp-ca.crt -verify_return_error </dev/null
```

`Verify return code: 0 (ok)` is what you want. If not:

- The system needs the certificate of your **CA**, not the one of the domain controller. That one changes each year
- The name must be the same as in the certificate. **Don't use an IP address**
- Certificate expired? See [LDAPS certificates](../security/encryption.md#ldaps-certificates)

**Don't switch off the certificate check** to make it work. Then somebody else can pretend to be your AD, and collect passwords.

## Microsoft Entra ID

!!! danger "Before 7 April 2027: update Connect Sync"
    Versions older than **2.6.84.0** stop synchronizing on that day. It must also use application-based sign-in. See [Entra ID](../../../../cloud/azure/identity/entra-id/index.md).

| | Cloud Sync | Connect Sync |
|---|---|---|
| Where it runs | small agents, several at once | one server, and one in reserve |
| Size | up to 150,000 objects per domain | larger |
| Special sync rules | only simple ones | yes |

New, and nothing special? Take Cloud Sync. Compare first: [Microsoft's guide](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/connect-to-cloud-sync-decision-guide).

**The sync server is Tier 0.** Protect it like a domain controller.

## vCenter

!!! warning "*Integrated Windows Authentication* is gone in vCenter 9.0"
    Older versions of this page still suggested it. Do you use it in 8.0? Change **before** the upgrade, or nobody from AD can sign in. Source: [KB 314324](https://knowledge.broadcom.com/external/article/314324).

- **AD over LDAPS:** steps on [vCenter — Procedures](../../../../virtualization/vmware/products/vcenter/operations/procedures.md)
- **A login service** (Entra ID, Okta, AD FS, PingFederate): with a second factor. Broadcom prefers this in 9.x
- Give rights to **groups**, not to people

## NSX

**System → User Management → LDAP**. Add the server with LDAPS and port 636, press *Check Status*, and then give roles to groups. See [NSX — Authentication](../../../../virtualization/vmware/products/nsx/security/authentication.md).

## Linux

```bash
# Red Hat, Rocky, Alma
sudo dnf install sssd-ad realmd adcli oddjob-mkhomedir
# What does the domain look like from here?
realm discover corp.example.com
# Asks for the password
sudo realm join -U <join-account> corp.example.com
# Only this group may sign in
sudo realm permit -g 'Linux_Admins@corp.example.com'
realm list
id '<username>@corp.example.com'
```

- **Without `realm permit`**, maybe everybody in the domain can sign in
- Time and DNS must come from the domain. Most join errors come from there
- After a join, keep one `root` session open until a domain user has signed in

## SIEM

Collect the *Security* log of **every** domain controller. A sign-in is only logged on the one that answered.

| Event | Means |
|---|---|
| 4625, 4771 | wrong sign-in |
| 4740 | account locked |
| 4720, 4726 | account created, deleted |
| 4728, 4732, 4756 | somebody was added to a group |
| 1102 | **somebody cleared the log** |

What to alarm on: [Alert on these events](../security/hardening.md#alert-on-these-events).

## See also

- [Active Directory — How It Works](how-it-works.md)
- [Active Directory — Design Standards](design-standards.md)
- [Active Directory — Ports](ports.md)
