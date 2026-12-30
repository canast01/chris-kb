---
tags:
  - veeam
  - operations
description: "Five-minute morning check for Veeam: failed jobs, warnings, machines without a backup, free space, malware events and running recoveries."
---
# Veeam — Morning Health Check

<div class="kb-summary">
Five minutes each morning: did all backups work, and is there space for tonight?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Failed jobs"
b: "Machines without\na backup"
c: "Free space"
d: "Malware\nevents"
e: "Write it\ndown"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Viewer
- **Changes:** nothing. This check only reads
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Run This Routine

With the [scripts](../scripts/index.md):

```bash
python3 veeam_check.py --free 20
python3 veeam_old_backups.py --hours 26
```

Or in the console:

| # | Look at | Good | If not |
|---|---|---|---|
| 1 | **Home > Last 24 Hours > Failed** | Empty | [Common Issues](../../troubleshooting/common-issues/index.md) |
| 2 | **Home > Last 24 Hours > Warning** | Each one is known | Open it, and read the yellow line. **Don't ignore it** |
| 3 | **Home > Last 24 Hours > Running** | No job that should have ended | Which step takes long? |
| 4 | **Home > Jobs**: disabled jobs | Each has a reason and a date | Ask, and turn it on |
| 5 | **Backup Infrastructure > Backup Repositories** | 20 % free or more | [Space on a repository](../procedures/index.md#space-on-a-repository) |
| 6 | **Home > Instant Recovery** | Empty | A machine there isn't on normal storage. **Finish it today** |
| 7 | **Home > Replicas > Active** | Empty | A failover isn't finished |
| 8 | **Inventory > Malware Detection** | Empty | Look at each machine. Tell the security team |

## What to Do First

1. A failed job of an important database: **now**. If Veeam cuts its transaction logs, they grow until the next good backup
2. Less than 10 % free: today, before the night
3. The same warning for three days: open a ticket
4. A malware event: tell the security team **before** you do anything else

A job that failed once and then worked by itself is fine. Write it down anyway: the third time, it's a pattern.

## Log

| Date | Failed | Warnings | Smallest free space | What did you do? | Who |
|---|---|---|---|---|---|
| | | | | | |

## See also

- [Health Checks](../health-checks/index.md) for each week and month
