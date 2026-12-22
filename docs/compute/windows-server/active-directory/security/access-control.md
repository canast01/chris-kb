---
tags:
  - security
  - windows
description: "Access Control reference covering Tiered Administration Model, Core Security Controls, AdminSDHolder Monitoring."
---
# Active Directory — Access Control

<div class="kb-summary">
Access Control reference covering Tiered Administration Model, Core Security Controls, AdminSDHolder Monitoring.

*Applies to: Windows Server 2019 / 2022*
</div>
![Active Directory — Access Control](../../../../assets/compute-windows-server-active-directory-security-access-cont.svg)

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Tiered Administration Model

Active Directory security is built around the three-tier admin model:

```d2
direction: right

a0: "Tier 0 admin account\nadm0-" {shape: rectangle}
p0: "Tier 0 admin workstation\nno internet or email" {shape: rectangle}
t0: "Tier 0\nDCs, AD CS, Entra Connect" {shape: rectangle}
a1: "Tier 1 admin account\nadm1-" {shape: rectangle}
p1: "Tier 1 admin workstation\nor jump server" {shape: rectangle}
t1: "Tier 1\nservers and applications" {shape: rectangle}
a2: "Helpdesk account" {shape: rectangle}
p2: "Standard workstation" {shape: rectangle}
t2: "Tier 2\nuser devices" {shape: rectangle}

a0 -> p0
p0 -> t0: "only way in"
a1 -> p1
p1 -> t1: "only way in"
a2 -> p2
p2 -> t2
```

| Tier | Scope | Examples | Access Restriction |
|---|---|---|---|
| Tier 0 | Identity infrastructure | DCs, ADCS, AAD Connect, CyberArk | Only from Tier 0 PAW |
| Tier 1 | Servers and services | App servers, SQL, ESXi | Only from Tier 1 PAW or jump host |
| Tier 2 | Workstations | End-user PCs | From standard workstation |

Tier model is enforced by GPO logon restrictions (`Deny log on locally`, `Deny access to this computer from the network`) and CyberArk safe membership.

## Core Security Controls

| Control | Implementation |
|---|---|
| Protected Users group | Disables NTLM, DES, RC4, and unconstrained delegation for members |
| AdminSDHolder | ACL template propagated every 60 min to all protected accounts |
| PAW | Dedicated hardened workstations; Tier 0 access only from Tier 0 PAW |
| LDAP signing | `Domain Controller: LDAP server signing requirements` = Require signing |
| LDAP channel binding | `Domain Controller: LDAP server channel binding token requirements` = Always |
| Kerberos AES-256 only | Disable RC4 via `Network security: Configure encryption types allowed for Kerberos` |
| Fine-grained PSO | Stricter password/lockout policies for admin and service accounts |
| Defender for Identity | Sensor on all DCs; detects lateral movement, pass-the-hash, DCSync |

## AdminSDHolder Monitoring

```powershell
# List all accounts protected by AdminSDHolder (adminCount=1)
Get-ADUser -Filter { AdminCount -eq 1 } -Properties AdminCount |
    Select-Object SamAccountName, DistinguishedName, AdminCount

# Check if non-privileged accounts have adminCount=1 (sign of ACL tampering or orphaned admin membership)
Get-ADUser -Filter { AdminCount -eq 1 } |
    Where-Object { (Get-ADUser $_ -Properties MemberOf).MemberOf -eq $null }
```

---

## See also

- [Active Directory — Authentication](../authentication/)
- [Active Directory — Hardening](../hardening/)
- [Active Directory — Encryption](../encryption/)
