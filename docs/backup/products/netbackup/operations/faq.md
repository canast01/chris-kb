---
tags:
  - netbackup
  - operations
  - faq
description: "Short answers about NetBackup: versions, the lost Java console, status codes, full storage, catalog, encryption, clients and VMware."
---
# NetBackup — FAQ

<div class="kb-summary">
Short answers to common questions.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
q: "Question"
a: "Short answer"
p: "Page with the steps"
q -> a -> p
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Basics

**Q: Is it Veritas or Cohesity?**

A: Cohesity. The company took over NetBackup from Veritas. Some addresses, such as SORT, still have the old name.

**Q: Which version should I run?**

A: 11.3 for new systems. See [Release Notes](../release-notes.md).

**Q: Master server or primary server?**

A: The same thing. *Primary* is the new word. Some commands still say *master*.

**Q: Where is the Java Administration Console?**

A: Gone since 11.2. Use `https://primary.example.com/webui/login`. The small Backup, Archive, and Restore program still exists.

**Q: Policy or protection plan?**

A: With policies, the backup team controls everything. With protection plans, owners of machines and databases pick a ready plan. Policies can do more. Don't protect the same machine with both, or you back it up twice.

## Jobs

**Q: What does status 1 mean?**

A: The backup is there, but some files are missing from it. Often a file was open. Look at the job details. Don't ignore it for months.

**Q: Where can I look up a status code?**

A: `bperror -S <code> -r`, or the [Status Codes guide](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0). The common ones are in [Common Issues](../troubleshooting/common-issues/index.md).

**Q: Why does a job wait for hours?**

A: It waits for storage, a drive, or a free place in a job limit. The job details name the reason. See [Diagnostics](../troubleshooting/diagnostics/index.md#a-job-waits).

**Q: Why did nothing run last night?**

A: Look for a deactivated policy, a closed start window, and stopped services on the primary server.

## Storage

**Q: I expired backups. Why is there no free space?**

A: MSDP frees it later, and only blocks that no other backup uses. See [Storage](procedures/index.md#storage).

**Q: May I delete files on the backup storage?**

A: Never. You would break other backups too.

**Q: Can somebody delete all our backups?**

A: Yes, if they get the right role, and nothing is locked. Use WORM storage and [two-person approval](../security/access-control/index.md#two-people-for-dangerous-steps).

## Catalog and Encryption

**Q: What if the primary server is lost?**

A: You install it again and recover the catalog. For that you need the recovery package and its passphrase. See [Recover the catalog](backup-restore/index.md#recover-the-catalog).

**Q: Are my keys in the catalog backup?**

A: Not by default. See [Don't lose the keys](../security/encryption/index.md#dont-lose-the-keys).

**Q: We lost the passphrase. What now?**

A: Set a new one at once, and run a catalog backup, while the server still works. If the server is already lost, see [article 100033743](https://support.cohesity.com/s/article/article-100033743).

## Clients and VMware

**Q: Does each virtual machine need the client?**

A: No. NetBackup reads it through vCenter. Databases inside the machine may still need a client for their logs.

**Q: Why is one disk missing from my VMware backup?**

A: Independent disks can't be in a snapshot, so NetBackup can't back them up. The same goes for iSCSI drives that the machine connects itself.

**Q: Do I have to upgrade all clients with the primary server?**

A: No. Clients can be older, never newer. See [the order](install-upgrade/index.md#the-order).
