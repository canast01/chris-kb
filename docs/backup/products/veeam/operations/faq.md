---
tags:
  - veeam
  - faq
description: "Short answers about Veeam: versions, retention, chains, encryption, immutability, replicas, MFA, licenses, restore speed and object storage."
---
# Veeam — FAQ

<div class="kb-summary">
Short answers to common questions about Veeam.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Question"
b: "Short answer\nhere"
c: "Page with\nthe steps"
a -> b
b -> c
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

**Q: Which version should I run?**

A: 13.2, or 12.3.2 P5 if you can't upgrade yet. Support for version 12 ends in February 2027. See [Release Notes](../release-notes.md).

**Q: Can I upgrade directly from version 11?**

A: No. The way to 13.2 starts at 12.3.1. Ask Veeam support about the steps before that.

**Q: I set 7 days. Why do I see more restore points?**

A: Newer points may still need the older ones. Veeam deletes a part of a chain only when nothing depends on it.

**Q: Why can't I choose "restore points" in a new job?**

A: Version 13 counts days for new jobs. Old jobs keep their setting.

**Q: Is a green job enough?**

A: No. It says that the data was copied. Only a restore proves that the machine starts. Use [SureBackup](backup-restore/index.md#prove-it-surebackup).

**Q: Is a replica a backup?**

A: No. It copies mistakes and viruses, too, and it has only few old states.

**Q: Is a storage snapshot a backup?**

A: No. If the storage system fails, the snapshot is gone, too.

**Q: I lost the encryption password. What now?**

A: If Enterprise Manager with password loss protection was connected **before**, it can help. Otherwise nobody can open the backups, not even Veeam. Change the password in the job now, so that at least new backups are safe.

**Q: Can I delete a locked backup?**

A: No, and that's the idea. Wait until the lock ends. Plan enough space.

**Q: Capacity tier: copy or move?**

A: *Copy* gives you a second copy. *Move* only makes space: the old backup is then in one place only.

**Q: The machine is slow during the backup. Why?**

A: Often when vSphere removes the snapshot. See [Common Issues](../troubleshooting/common-issues/index.md#vm-hangs-at-the-end-of-the-backup).

**Q: Can I use MFA for scripts?**

A: No. Use an application (13.2), or a separate service account. See [Authentication](../security/authentication/index.md#scripts-and-monitoring).

**Q: Does Instant Recovery replace a restore?**

A: It's the first half. The machine runs from the backup until you choose **Migrate to production**.

**Q: Do I have to turn off the VM before a planned failover?**

A: No. Veeam does it, after it has copied the last changes.

**Q: May I back up the backup server with Veeam?**

A: Use the **configuration backup**. Veeam says not to rely on a normal backup job for its own server.

**Q: What does the free Community Edition offer?**

A: Up to 10 machines, without support. Good for learning. See [Veeam's comparison](https://www.veeam.com/products/free/backup-recovery.html).
