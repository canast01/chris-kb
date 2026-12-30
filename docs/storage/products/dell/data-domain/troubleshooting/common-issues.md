---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Find the right page for a Dell PowerProtect Data Domain problem."
---
# Dell Data Domain Common Issues

<div class="kb-summary">
Where to go for each kind of problem.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain Common Issues](../../../../../assets/storage-dell-data-domain-troubleshooting-common-issues.svg)

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

## Find your problem

| Problem | Go to |
|---|---|
| Replication is behind or in error | [Before you change replication](../operations/common-issues.md#before-you-change-replication) |
| Backup software can't sign in | [Sign-in problems](../operations/common-issues.md#backup-software-cant-sign-in) |
| File system isn't running | [File system](../operations/common-issues.md#file-system-isnt-running) |
| A disk has failed | [Disks](../operations/common-issues.md#a-disk-has-failed) |
| Backups are slow | [Slow backups](../operations/common-issues.md#slow-backups) |
| Space is low | [Running cleaning](../operations/procedures.md#running-cleaning) |

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Verify resolution

- The problem is gone and there are no new alerts
- A test backup and a test restore worked

---

## See also

- [Data Domain — Diagnostics](../diagnostics/)
- [Data Domain — Escalation](../escalation/)
- [Data Domain — Health Checks](../../operations/health-checks/)
