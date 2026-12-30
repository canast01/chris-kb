---
tags:
  - netbackup
  - learning-path
description: "Learn NetBackup in six steps: parts, first backup, restores, catalog protection, daily checks and security."
---
# NetBackup — Learning Path

<div class="kb-summary">
Learn NetBackup in six steps. Do each step on a test system.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
a: "1. The parts"
b: "2. First backup"
c: "3. Restore"
d: "4. Catalog"
e: "5. Daily checks"
f: "6. Protect it"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before You Start

You need two or three Linux or Windows test machines. An evaluation license works for 60 days. After that, the services stop. See [the installation guide](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v13834345-174078332).

## 1. The Parts

Read [How It Works](../architecture/how-it-works/index.md).

**You're done when** you can explain these five words: primary server, media server, client, catalog, policy.

## 2. First Backup

Follow [Deploy](../deploy/index.md) up to the first policy.

**You're done when** a job in the Activity monitor ends with status 0.

## 3. Restore

Follow [Backup and Restore](../operations/backup-restore/index.md). Restore one file to a different folder, and compare it with the original.

**You're done when** you restored a file, and a whole virtual machine if you have VMware.

## 4. The Catalog

The catalog knows which backup is where. Without it, your backups are very hard to use.

1. Make a catalog policy
2. Set the passphrase
3. Read [how to recover the catalog](../operations/backup-restore/index.md#recover-the-catalog)

**You're done when** you know where the recovery file is, and who has the passphrase.

## 5. Daily Checks

Do the [Health Checks](../operations/health-checks/index.md) for a week. Try the [scripts](../operations/scripts/index.md).

**You're done when** you can find the reason for a failed job on your own. Start with [Common Issues](../troubleshooting/common-issues/index.md).

## 6. Protect It

Attackers delete backups first. Read [Hardening](../security/hardening/index.md) and [Encryption](../security/encryption/index.md).

**You're done when** at least one copy of your test backups can't be deleted before its time.

## Training and Guides

- [NetBackup 11.3 documentation](https://docs.cohesity.com/docs/netbackup/11.3/)
- [Administrator's Guide, Volume I](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0)
- [API guide](https://sort.veritas.com/public/documents/nbu/11.3/windowsandunix/productguides/html/getting-started/)

## See also

- [COH-284 Exam Map](exam-map.md)
- [Deploy](../deploy/index.md)
- [FAQ](../operations/faq.md)
