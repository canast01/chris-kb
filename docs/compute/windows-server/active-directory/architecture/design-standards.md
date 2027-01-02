---
tags:
  - architecture
  - windows
description: "A simple standard for Active Directory: OUs, names, group policies, password rules, service accounts and the three admin tiers."
---
# Active Directory Standards

<div class="kb-summary">
Simple rules for folders (OUs), names, policies and admin accounts.

*Applies to: Active Directory on Windows Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
r: "Domain"
a: "Admin OU:\nonly Tier 0 admins"
s: "Servers, workstations,\nusers, groups"
p: "Group policies"
r -> a
r -> s
p -> s: "count here"
```
## OUs

An OU is a folder in AD. Make one only for a **reason**: another team manages it, or another policy counts there.

```text
corp.example.com
├─ Admin              Tier 0, Tier 1, admin computers
├─ Servers            by site or by team
├─ Workstations       by site
├─ Users              staff, external
├─ Groups
└─ Service Accounts
```

- **New computers don't belong in `CN=Computers`.** You can't link a policy to that folder. Move them, or change where new ones go with `redircmp`
- **Admin** is managed only by Tier 0 admins
- Protect each OU from accidental deletion. New ones have this by default

## Names

| What | Pattern | Example |
|---|---|---|
| Person | `first.last` | `john.smith` |
| Admin, servers | `adm1-` | `adm1-jsmith` |
| Admin, domain | `adm0-` | `adm0-jsmith` |
| Service account | `svc-` | `svc-backup` |
| Group of people | `GG_` | `GG_Server_Admins` |
| Group with rights | `DL_` | `DL_FileShare_HR_RW` |
| Computer | site, type, number | `LDNDC01` |

Put people in a `GG_` group, put that group in a `DL_` group, and give rights only to the `DL_` group. Computer names: 15 characters at most.

## Group Policies

- **One policy, one purpose.** The name says where and what: `PROD-SERVERS-SecBaseline`
- Leave the two *Default* policies alone, and make your own
- Write the owner and the last check date into the comment
- Before each change, save a backup and a report:

```powershell
New-Item -ItemType Directory -Path 'C:\GPOBackup' -Force
Backup-GPO -Name 'PROD-SERVERS-SecBaseline' -Path 'C:\GPOBackup'
Get-GPOReport -Name 'PROD-SERVERS-SecBaseline' -ReportType Html -Path 'C:\GPOBackup\before.html'
```

- Test on a few computers first, with *Security Filtering*

For the security settings, start with [Microsoft's baseline](../security/hardening.md#use-microsofts-security-baseline), and don't collect your own.

## Passwords

| Who | Length | Changes |
|---|---|---|
| Everybody | 14 or more | when it may be known to somebody else |
| Admins | 20 or more, and a second factor | as your security team decides |
| Services | none: use a **gMSA** | Windows does it alone |

- Microsoft's baseline no longer asks for a change every 60 or 90 days. **Your auditor or contract may still want it**, so ask first
- One domain has one normal password rule. Other rules for some people need a *fine-grained policy*. It counts for **users and global groups**, not for OUs and not for name patterns

```powershell
# Which extra rules are there, and which one counts for this person?
Get-ADFineGrainedPasswordPolicy -Filter * | Select-Object Name, Precedence, MinPasswordLength
Get-ADUserResultantPasswordPolicy -Identity '<username>'
```

More: [Password rules](../security/authentication.md#password-rules).

## Service Accounts

1. **gMSA:** Windows changes the password, and nobody knows it. Works for most Windows services
2. **dMSA:** new in Windows Server 2025. Can take over from an old account
3. **Normal account:** only if the program can't do anything else. 25 characters or more, from the password safe, with rights only where it needs them

How to make one: [Service accounts](../security/authentication.md#service-accounts).

## Three Tiers for Admins

| Tier | What | Sign in from |
|---|---|---|
| 0 | domain controllers, certificate server, Entra Connect, password vault | its own admin computer |
| 1 | servers, VMware, storage, backup | its own admin computer or jump server |
| 2 | PCs of the users | help desk |

**The most important rule:** an account of a higher tier **never** signs in to a lower one. Otherwise somebody on a PC can steal the key to the whole domain.

!!! tip "VMware and backup can be Tier 0"
    Whoever manages the hosts with your domain controllers, or their backups, can copy the whole domain. So treat them like Tier 0.

Set it up: [Access Control](../security/access-control.md#split-your-admins-into-tiers). Source: [Microsoft's tier model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/tier-model).

## Kerberos

| Setting | Normal |
|---|---|
| Ticket lifetime | 10 hours |
| Can be renewed for | 7 days |
| Clock difference | 5 minutes at most |
| Encryption | AES. **Since July 2026, updated domain controllers refuse old RC4 by default** |

You normally don't have to change anything. Does something old fail? See [RC4](../security/encryption.md#kerberos-and-rc4).

## See also

- [Active Directory — How It Works](how-it-works.md)
- [Active Directory — Integrations](integrations.md)
- [Active Directory — Security](../security/index.md)
