---
tags:
  - backup
  - veeam
  - quick-start
description: "Your first hour with a Veeam backup server that you take over: version, failed jobs, missing machines, free space, protected copies and restore tests."
---
# Veeam Day 1 — New Environment Checklist

<div class="kb-summary">
Your first hour with a Veeam server that you take over: do the backups work, and is there a copy that an attacker can't delete?

*Applies to: Veeam Backup & Replication 13.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "1. What is it?"
h: "2. Is it healthy?"
u: "3. Who uses it?"
r: "4. Could you get\nit back?"
n: "5. Write it down"
w -> h -> u -> r -> n
```

**In the first hour, only look.** Don't start, change or delete a job. A job that seems useless can hold the only copy of something.

## Before you begin

- **Access:** your own account with the role *Backup Viewer*
- **People:** who looked after it before? Who may ask for a restore?

## 1. What Is It?

| Question | Where in the console |
|---|---|
| Which version? | The menu's **Help → About** |
| Where are the backups stored? | **Backup Infrastructure → Backup Repositories** |
| Which servers belong to it? | **Backup Infrastructure → Managed Servers** |
| Which jobs are there? | **Home → Jobs** |

Is the version current? Veeam servers are a favorite target, so old versions are a real risk: [Release notes](../../backup/products/veeam/release-notes.md).

## 2. Is It Healthy?

Do the [morning check](../../backup/products/veeam/operations/morning-health-check/index.md). Then look back further: which jobs have failed for weeks?

```powershell
# Sessions of the last 7 days that didn't end well, counted for each job
$since = (Get-Date).AddDays(-7)
Get-VBRBackupSession |
  Where-Object { $_.CreationTime -ge $since -and "$($_.Result)" -ne 'Success' } |
  Group-Object JobName | Sort-Object Count -Descending | Format-Table Count, Name
```

An empty list can also mean that **no job ran**.

## 3. Who Uses It?

**Which machines have no backup?** This is the most important question of the day. Compare the list from vCenter with **Home → Backups**, and ask about each machine that's missing.

## 4. Could You Get the Data Back?

- **Is there a second copy,** in another place?
- **Is there a copy that can't be changed or deleted,** also not by an admin?
- **Is the backup encrypted?** Then you need the password. Check that it's in the password store
- **Is there a backup of Veeam's own configuration,** and is it on another server?
- **When was the last restore test?** Not "the job is green", but a machine that really started

If nobody knows, plan a [test restore](../../backup/products/veeam/operations/backup-restore/index.md) this week.

## 5. Write It Down

| What | Why |
|---|---|
| Servers, addresses, version | You need them when Veeam itself is down |
| Repositories, free space today | Look again in a week, and you know how fast it grows |
| Machines without a backup, with a reason | Somebody will ask |
| Where the encryption password is | **Without it, the backups are worthless** |
| License: end date | Look now, not when a job stops |

## Verify

- You know the newest restore point of your three most important machines
- You get a message yourself when a job fails
- Each failed job has a ticket

## See also

- [Veeam health checks](../../backup/products/veeam/operations/health-checks/index.md)
- [Veeam PowerShell](../cheat-sheets/veeam-powershell.md)
- [vSphere Day 1](vsphere-day1.md)
