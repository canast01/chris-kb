---
tags:
  - troubleshooting
  - active-directory
  - windows-server
  - known-issues
description: "Catalog of known Active Directory bugs, error codes, and workarounds covering replication, DNS, authentication, and FSMO role issues."
---
# Active Directory — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known Active Directory bugs, error codes, and workarounds covering replication, DNS, authentication, and FSMO role issues.

*Applies to: Windows Server 2019 / 2022 Active Directory Domain Services*
</div>
![Active Directory — Known Issues and Error Codes](../../../../assets/compute-windows-server-active-directory-troubleshooting-know.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
replication: "Replication" {shape: rectangle}
authentication: "Authentication" {shape: rectangle}
dns: "DNS" {shape: rectangle}
fsmo_roles: "FSMO Roles" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> replication: investigate
symptom -> authentication: investigate
symptom -> dns: investigate
symptom -> fsmo_roles: investigate
replication -> resolution
authentication -> resolution
dns -> resolution
fsmo_roles -> resolution
```

## Before you begin

- `dcdiag /c` runs all DC health checks — address all failures before further troubleshooting.
- `repadmin /showrepl` shows replication status between DCs.
- Kerberos authentication failures almost always trace to clock skew (>5 minutes) or DNS.

## Replication

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `Replication error 1722: The RPC server is unavailable` | All | TCP 135 + dynamic RPC range blocked between DCs | Open TCP 135 + 49152-65535 between all DCs; verify `netlogon` service running | N/A |
| `USN rollback detected` — DC isolated from replication | All | VM snapshot restored to old state; USN regressed | Demote and re-promote affected DC; do not restore AD DCs from VM snapshots | N/A |
| Replication `lingering objects` warning | All | DC offline for >TSL period (default 180 days) | Find a healthy reference DC, then run `repadmin /removelingeringobjects` with `/advisory_mode` first. Review the results before removing anything | N/A |

## Authentication

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `Kerberos error: clock skew too great` | All | Client clock differs from DC clock by >5 minutes | Sync NTP on client; configure all hosts to same NTP source as DCs | N/A |
| LDAP `49 — Invalid credentials` | All | Account locked out or wrong password | Check: `Get-ADUser -Identity <name> -Properties LockedOut` | N/A |
| `No logon servers available` for domain users | All | All DCs unreachable (network/firewall) | Verify TCP 88 (Kerberos), 389 (LDAP), 445 (SMB) from client to DC | N/A |

## DNS

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `_msdcs` SRV records missing | All | AD-integrated DNS zone not replicating | Force DNS replication: `repadmin /syncall /Ade`; check `dnscmd /zoneinfo` | N/A |
| DC IP change not reflected in DNS | All | DC DNS A record not updated automatically | Manually update DC's DNS record; verify `netlogon` DNS registration: `nltest /dsregdns` | N/A |

## FSMO Roles

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `Cannot change password — PDC emulator unreachable` | All | PDC FSMO role holder offline | Bring the PDC emulator back, or transfer the role if it is reachable. Seizing it is a last resort. Before seizing a role, confirm the old DC is permanently offline. **Never reconnect it with its old roles**: rebuild it or forcibly demote it, and clean up its metadata. See [transfer or seize roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/transfer-or-seize-operation-master-roles-in-ad-ds) | N/A |
| `Schema modification failed` | All | Schema Master FSMO offline | Bring the Schema Master back or transfer the role. Schema changes can usually wait, so seizing it is a last resort. Before seizing a role, confirm the old DC is permanently offline. **Never reconnect it with its old roles**: rebuild it or forcibly demote it, and clean up its metadata. | N/A |

## See also

- [Active Directory — Common Issues](../common-issues/)
- [Windows Server — Known Issues](../../troubleshooting/known-issues.md)
- [CyberArk — Known Issues](../../../../security/products/cyberark/troubleshooting/known-issues.md)
