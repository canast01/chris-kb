---
tags:
  - commvault
  - operations
  - faq
description: "Short answers about Commvault: job status, retention, free space, deduplication, copies, upgrades, DR backups, tokens and passwords."
---
# Commvault — FAQ

<div class="kb-summary">
Short answers to common questions.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
q: "Question"
s: "Short answer"
p: "Page with\nthe steps"
q -> s -> p
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


## Backups and Jobs

**Q: A job says *Completed With One or More Errors*. Is that good enough?**

A: No. You can restore a part, but something is missing. Open the job, and look which files or machines.

**Q: A job is *Pending*. Must I do something?**

A: Commvault tries again by itself. Read the reason. If it's the same after an hour, solve it. See [Common Issues](../troubleshooting/common-issues/index.md).

**Q: The job was good, but no machine was saved. How?**

A: The VM group was empty, and **Allow empty content** is on. Check the rules of the group.

**Q: Does each new virtual machine get a backup?**

A: Only if a rule of a VM group finds it. Check once a week.

## Space and Retention

**Q: I made the retention shorter. Why is there no more free space?**

A: The cleaning runs each day at 12:00. After that, blocks that other backups still use must stay. See [When data disappears](../architecture/how-it-works/index.md#when-data-disappears).

**Q: Why are there backups that are older than the retention?**

A: By default, there must also be enough newer full backups. This protects you when backups stop working.

**Q: Can I delete files in the storage folder?**

A: Never. Many backups share these blocks.

**Q: Should I seal the deduplication database to fix a problem?**

A: Not without support. After sealing, all data is stored again, and you need much more space.

## CommServe

**Q: The CommServe is down. Are my backups lost?**

A: No. But no new job starts. Recover it with [the DR backup or LiveSync](backup-restore/index.md#recover-the-commserve).

**Q: Is a VM snapshot of the CommServe a good backup?**

A: No. Commvault warns that going back to it can lose data.

**Q: Can I install a new CommServe on Windows?**

A: That's deprecated since 11.40. Use Linux. An existing Windows server can still be upgraded.

**Q: Which version should I run?**

A: For most, 11.44. It has support until December 2028. See [Release Notes](../release-notes.md).

## Security

**Q: Two-factor is on, but some people aren't asked. Why?**

A: They sign in with single sign-on. Turn on the second step in your identity provider. See [Authentication](../security/authentication/index.md).

**Q: What is the difference between Compliance lock and Storage lock?**

A: Compliance lock is a rule inside Commvault. Storage lock is a lock in the storage itself. **Only Storage lock also stops someone who attacks the storage directly.** See [Hardening](../security/hardening/index.md#locked-copies).

**Q: Can I shorten a locked backup if I made a mistake?**

A: No. That's the idea of it. Test with a few days first.

**Q: A script's token stopped working after I copied it to a second server. Why?**

A: An old token pair was used again, so Commvault deleted the chain. Give each server its own token. See [Scripts](scripts/index.md).
