---
tags:
  - veeam
  - learning
description: "Learn Veeam Backup & Replication in six steps: parts, first backup, restores, a safe second copy, daily checks and protection."
---
# Veeam — Learning Path

<div class="kb-summary">
Learn Veeam in six steps. Each step has something to read and something to do.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "1. Parts"
b: "2. First\nbackup"
c: "3. Restore"
d: "4. Second\ncopy"
e: "5. Daily\nchecks"
f: "6. Protect"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

You need a test server. The free Community Edition is enough for most steps.

| Step | Read | Do | You're ready when |
|---|---|---|---|
| 1. Parts | [How It Works](../architecture/how-it-works/index.md) | Draw your own backup path on paper | You can say what a proxy and a repository do |
| 2. First backup | [Initial Deployment](../deploy/index.md) | Install Veeam and back up one test VM | The job ends with **Success** |
| 3. Restore | [Backup and Restore](../operations/backup-restore/index.md) | Get back one file, then the whole VM | You did both without help |
| 4. Second copy | [Design Standards](../architecture/design-standards/index.md) | Make a backup copy job to a second place | You can restore from the copy |
| 5. Daily checks | [Morning Health Check](../operations/morning-health-check/index.md) | Do the check for five days | You know the cause of each warning |
| 6. Protect | [Hardening](../security/hardening/index.md) | Run the Security & Compliance Analyzer | You can explain each line that isn't **Passed** |

**Step 3 matters most.** A backup that you never restored is only a hope.

## Words to Know

| Word | Meaning |
|---|---|
| Restore point | The state of a machine at one time |
| Full, incremental | A full backup has everything. An incremental has only what changed |
| Chain | One full backup and the incrementals after it. **If one file is lost, all later points are lost** |
| Proxy | The server that reads the data |
| Repository | The place where backups are stored |
| Scale-out repository | Several repositories that act as one |
| Immutable | Can't be changed or deleted until a set date |
| GFS | Keeps some weekly, monthly and yearly full backups for longer |
| RPO | How much new data you may lose |
| RTO | How long the restore may take |

## See also

- [VMCE+ v13 Exam Map](exam-map.md)
- [Veeam's own guide](https://helpcenter.veeam.com/docs/vbr/userguide/overview.html)
- [FAQ](../operations/faq.md)
