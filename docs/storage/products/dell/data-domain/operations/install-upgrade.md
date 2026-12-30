---
tags:
  - dell
  - operations
description: "Choose a DD OS version, check backup software and hardware support, and plan an upgrade."
---
# Data Domain — Install & Upgrade

<div class="kb-summary">
Which DD OS version to choose, what to check first, and how to plan the upgrade.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Install & Upgrade](../../../../../assets/storage-dell-data-domain-operations-install-upgrade.svg)

## Before you begin

- **Access:** an administrator account on the Data Domain, and a Dell Support account
- **Timing:** use an approved change window. Plan for a restart and for backups to stop, unless Dell's guide for your upgrade says otherwise
- **People:** involve the backup team, and Dell support if anything is unclear
- **Guide:** have Dell's release notes and upgrade guide for your exact versions

---

## Choose a version

| Version | Use it when |
|---|---|
| 8.6.1 (LTS2026) | This is Dell's recommended version |
| 8.9 | You need a feature that's only in this release |
| 8.3.1 or 7.13.1 (older LTS) | You're already on it. Support ends June 30, 2027, so plan your move |
| 7.12 or older | Don't. Support for 7.12, 7.11 and 7.10.1 has ended |

Dates and sources are in the [release notes](../release-notes.md).

## Backup software

| Software | What the vendor says | Source |
|---|---|---|
| Veeam 13.2 | Supports DD OS 7.9 to 8.9. On other versions, **jobs to that repository fail to start** | [Veeam 13.2 release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html) |
| Commvault 11.44 | DD Boost is built in. You don't need a plug-in | [Commvault: DD Boost library](https://documentation.commvault.com/11.44/software/data_domain_boost_storage_library.html) |
| NetBackup 11.2 and 11.3 | Uses Dell's OpenStorage plug-in. 11.2 added plug-in 8.6 for Oracle Linux 10 and Rocky Linux 10. 11.3 added the DDVE 8.7 plug-in for SUSE 16 | [NetBackup 11.2 support changes](https://docs.cohesity.com/docs/netbackup/11.2/103228346-171368441-0/v172451039-171368441), [NetBackup 11.3 support changes](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0/v174104436-174078045) |

For any other software, check its own support list **and** Dell's. Don't upgrade until both allow the new version.

## Hardware

- DD9910, DD9410, DD6410 and newer models can't run DD OS 7.13.1. Source: [Dell KB 000081247](https://www.dell.com/support/kbdoc/en-us/000081247)
- Look up your model's support dates by service tag on [Dell Support](https://www.dell.com/support). The old model table here had speeds and support dates that nobody had checked, so it was removed

## Plan the upgrade

!!! danger "Setup and change commands removed: don't use saved copies"
    Nobody had checked them against a Dell guide, and our own pages gave different versions of the same command, so some had to be wrong. On a backup system, a wrong command can stop backups, lock data or lose it. Use Dell's guide for your exact DD OS version, or DD System Manager, and make **one approved change at a time**.

```d2
direction: down

check: "Do Dell and your backup software\nboth support the new version?" {shape: diamond}
stop: "Don't upgrade yet\nPick another version or ask Dell" {shape: rectangle}
healthy: "Are there no alerts, no failed disks,\nand is replication up to date?" {shape: diamond}
fix: "Fix it first with Dell support" {shape: rectangle}
quiet: "Stop new backup jobs\nWait for running jobs to finish" {shape: rectangle}
up: "Upgrade with Dell's guide\nfor your exact versions" {shape: rectangle}
test: "Run a test backup\nand a test restore" {shape: rectangle}

check -> stop: "No or not sure"
check -> healthy: "Yes"
healthy -> fix: "No or not sure"
fix -> healthy: "Check again"
healthy -> quiet: "Yes"
quiet -> up
up -> test
```

1. Read Dell's release notes for the new version. Check whether you must go through another version first.
2. Get the upgrade file from Dell Support only, and compare its checksum with the one Dell shows.
3. Run the [health checks](health-checks.md). Fix every problem before you start.
4. Save the system's configuration the way Dell's guide says.
5. Have the backup team pause jobs. Check that no backup, restore, replication or cleaning is running.
6. Upgrade with Dell's guide. **For a high-availability pair, ask Dell for the right order.** The steps that were here weren't checked.
7. If it fails, **don't try again**. Keep the logs and contact Dell support.

## Replace an old system

1. Copy the backups to the new system with replication or your backup software. Plan it with Dell and the backup team.
2. Point the backup software at the new system, then run a test backup and a test restore.
3. Keep the old system until every backup on it has been copied or has expired, including those under a legal hold.
4. Get approval from the backup and data owners before you wipe or return anything.

---

## Verify

- The system shows the version you expect
- There are no new alerts, and replication is catching up
- A test backup **and** a test restore worked for each backup application

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — Health Checks](../health-checks/)
