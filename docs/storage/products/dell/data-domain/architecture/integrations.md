---
tags:
  - architecture
  - dell
description: "How Veeam, Commvault, NetBackup, PowerStore and Dell AIOps connect to Dell PowerProtect Data Domain."
---
# Data Domain — Integrations

<div class="kb-summary">
How backup software and Dell tools connect to Data Domain, and what each vendor says to check.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Integrations](../../../../../assets/storage-dell-data-domain-architecture-integrations.svg)

## DD Boost Backup Flow

```d2
direction: down

a: "Backup application" {shape: rectangle}
l: "DD Boost library\non the backup server" {shape: rectangle}
f: "Compare segments with\nwhat is already stored" {shape: rectangle}
s: "Send only the new segments" {shape: rectangle}
dd: "Data Domain\ncompresses and stores them" {shape: cylinder}

a -> l
l -> f
f -> s
s -> dd: "network"
```

## Veeam

- Veeam 13.2 supports DD OS **7.9 to 8.9**. On other versions, jobs to that repository fail to start. Source: [Veeam 13.2 release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html)
- Open TCP 111, 2049 and 2052 from the backup server or gateway server. Source: [Veeam: ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html)
- The Security & Compliance Analyzer expects **Compliance** retention lock mode on Data Domain. Source: [Veeam Security & Compliance Analyzer](https://helpcenter.veeam.com/docs/vbr/userguide/best_practices_analyzer.html). Compliance mode is very hard to undo, so read [Design Standards](design-standards.md#retention-lock) first

## Commvault

- DD Boost is **built in**. You don't install a plug-in. The old steps here said you did, and named a library type that isn't in its guide. Source: [Commvault: DD Boost library](https://documentation.commvault.com/11.44/software/data_domain_boost_storage_library.html)
- There are two library types: **Boost Access Library** and **Boost Client Library**
- For retention lock, turn it on for the MTree **before** you turn on Storage lock in Commvault. With Commvault deduplication, set these limits on Data Domain. Source: [Commvault: enabling WORM](https://documentation.commvault.com/11.44/software/enabling_worm.html)

| Limit on Data Domain | How to work it out | Example for 14 days |
|---|---|---|
| Minimum | Commvault retention minus 1 day | 13 days |
| Maximum | Twice the Commvault retention, plus 1 day | 29 days |

## NetBackup

NetBackup uses Dell's OpenStorage plug-in.

- NetBackup 11.2 added plug-in 8.6 for Oracle Linux 10 and Rocky Linux 10. Source: [NetBackup 11.2 support changes](https://docs.cohesity.com/docs/netbackup/11.2/103228346-171368441-0/v172451039-171368441)
- NetBackup 11.3 added the DDVE 8.7 plug-in for SUSE 16. Source: [NetBackup 11.3 support changes](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0/v174104436-174078045)

## PowerStore

PowerStore can send backups to Data Domain as a **remote system**. It needs a storage unit and a DD Boost address, which can be an IPv4 address or a full DNS name. Source: Dell *PowerStore CLI Reference Guide*.

## Dell AIOps (formerly CloudIQ)

Needs DD OS 7.4.0.5 or later, or 7.6 or later for performance data.

1. In DD System Manager, go to **Maintenance > Support > Configuration** and select **Configure**.
2. Under **Share data with APEX AIOps Observability**, select **Enable**.
3. Check that the system appears in Dell AIOps.

Performance data is collected every 5 minutes. Capacity and settings are collected every hour. Source: Dell white paper *Dell AIOps: A Detailed Review* (H15691). See also [Dell's setup article](https://www.dell.com/support/kbdoc/000183656).

## Removed from this page

The Avamar, NFS, SMB, REST API, SNMP and LDAP steps had no source, and some disagreed with our other pages. Use Dell's guides for your DD OS version.

---

## See also

- [Data Domain — How It Works](../how-it-works/)
- [Data Domain — Design Standards](../design-standards/)
- [Data Domain — Ports](../ports/)
