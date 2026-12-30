---
tags:
  - dell-data-domain
  - faq
  - operations
description: "Short answers about Dell PowerProtect Data Domain versions, upgrades, space, speed and restores."
---
# Dell Data Domain — Frequently Asked Questions

<div class="kb-summary">
Short answers to common Data Domain questions.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain — Frequently Asked Questions](../../../../../assets/storage-dell-data-domain-operations-faq.svg)

## Versions

**Q: Which DD OS version should I use?**
A: Dell recommends 8.6.1, the LTS2026 release. The latest feature release is 8.9. See the [release notes](../release-notes.md) for dates and sources.

**Q: How do I check the version?**
A: Look in DD System Manager, or run `system show version`. We haven't checked that command against Dell's guide.

**Q: Can I upgrade without stopping backups?**
A: Don't count on it. Plan a window, pause the jobs, and follow Dell's guide. See [Install & Upgrade](install-upgrade.md).

## Setup

**Q: Do I need a plug-in for DD Boost?**
A: It depends on the software. Commvault has it built in. NetBackup uses Dell's OpenStorage plug-in. See [Integrations](../architecture/integrations.md).

**Q: Which ports does DD Boost need?**
A: Veeam lists TCP 111, 2049 and 2052. See [Ports](../architecture/ports.md).

**Q: How do I add space for a new backup application?**
A: Agree on the name, size and retention with the backup team, then use Dell's guide. See [Procedures](procedures.md#add-storage-for-a-backup-application).

## Problems

**Q: The system is more than 80% full. What do I do?**
A: Find out what changed with the backup team. Don't delete backups or shorten how long they're kept just to free space. Use [the cleaning checks](procedures.md#running-cleaning) before you start cleaning.

**Q: Backups are slower than usual. Where do I start?**
A: Check whether cleaning, replication or a disk rebuild is running, then look for network errors. See [Common Issues](common-issues.md#slow-backups).

## Restores

**Q: Can I get single files back from Data Domain?**
A: Restore them with the backup software that wrote them. It knows how the backup is stored.

**Q: Does replication replace a backup?**
A: No. A mistake or an attack on the source can be copied too. Keep a protected copy, and test restores.

## See Also

- [Dell Data Domain Operations](index.md)
- [Dell Data Domain Troubleshooting](../troubleshooting/index.md)
