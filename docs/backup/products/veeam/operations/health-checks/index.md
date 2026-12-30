---
tags:
  - veeam
  - operations
description: "Weekly, monthly and yearly checks for Veeam: updates, SureBackup, space trend, second copy, configuration backup, certificates and restore tests."
---
# Veeam — Health Checks

<div class="kb-summary">
What to check each week, each month, and twice a year.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
d: "Day: jobs\nand space"
w: "Week: SureBackup,\nupdates"
m: "Month: copies,\nconfiguration"
y: "Half year: restore\nby hand"
d -> w
w -> m
m -> y
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Viewer for most checks, Backup Administrator for settings
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

Each day: [Morning Health Check](../morning-health-check/index.md).

## Run This Routine

This is the weekly check. It takes about 20 minutes.

| # | Check | Where | Good |
|---|---|---|---|
| 1 | SureBackup | **Home > Jobs > SureBackup** | Ran this week, all machines passed |
| 2 | Updates | **Veeam Updater** | Nothing is waiting |
| 3 | Components | **Backup Infrastructure**: every server | No **Out of date**, none offline |
| 4 | Machines without a backup | `veeam_old_backups.py --hours 26` | Only retired ones |
| 5 | New machines | Compare vCenter with **Home > Backups** | Every new VM has a backup, or a reason why not |
| 6 | Failed runs this week | `veeam_sessions.py --days 7 --failed` | No job more than twice |
| 7 | Free space, compared to last week | **Backup Repositories** | Enough for the next 8 weeks |
| 8 | Requests that wait for approval | **Home > Pending approvals** (with four-eyes) | None is old |

```bash
python3 veeam_sessions.py --days 7 --failed > failed.csv
cut -d, -f1 failed.csv | sort | uniq -c | sort -rn | head      # which jobs fail most?
```

## Each Month

- [ ] **Configuration backup:** did it run, is it encrypted, and is it on another server?
- [ ] **Second copy:** what's the newest restore point there? Look at the copy itself, not only at the job
- [ ] **Capacity tier:** no old offload errors under **History > Storage**
- [ ] **Security & Compliance Analyzer:** no new line with **Not implemented**
- [ ] **Health check of the backup files** ran in each job. By default it runs on the last Saturday of the month
- [ ] **License:** end date and number of used instances
- [ ] **Security advisories:** compare your build with the [Release Notes](../../release-notes.md)
- [ ] **Secrets and certificates** that end in the next 60 days
- [ ] **Old snapshots** in vCenter that Veeam left behind (`VEEAM BACKUP TEMPORARY SNAPSHOT`)

### If the Health Check Finds Damage

- Normal repository: Veeam repairs the data from the original machine in the same run, if it can
- **Hardened repository:** no repair is possible. Start an **Active Full** for this job **today**
- Then look for the cause: disks, controller, memory

## Twice a Year

1. Restore a file, a database and a whole machine **from the second copy**
2. Restore the configuration backup on a test server that **can't reach** the real network
3. Open an encrypted backup with the password from the password store
4. Compare the time with what you promised (RTO)
5. Check who has which [role](../../security/access-control/index.md#check-every-three-months)
6. Put the results in the [restore test log](../backup-restore/index.md#restore-test-log)

## Space Trend

```text
weeks until full = (free space now - 20 % reserve) / (used now - used last week)
```

Example: 40 TB in total, 14 TB free, 0.5 TB more each week. (14 - 8) / 0.5 = **12 weeks**. Order disks when it's less than your delivery time and 4 weeks.

## See also

- [Morning Health Check](../morning-health-check/index.md)
- [Scripts](../scripts/index.md)
