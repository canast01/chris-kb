---
tags:
  - dr
  - backup
description: "How to prove that backups can be restored: what each kind of check finds, commands for Veeam, NetBackup, Commvault and SQL Server, a schedule, and restore tests."
---
# Backup Validation

<div class="kb-summary">
A green backup job shows that data was written. It doesn't show that you can restore it. This page explains the checks in between, and the only full proof: a restore.

*Applies to: Veeam Backup & Replication 12 and 13 · NetBackup 10 and 11 · Commvault 11.x*
</div>

---

## What each check proves

```d2
direction: right

a: "Job succeeded\ndata was written"
b: "Integrity check\nthe file isn't damaged"
c: "Boot test\nthe machine starts"
d: "Application test\nthe data is usable"
e: "Timed recovery test\nyou meet the target"

a -> b -> c -> d -> e: "more proof, more work"
```

| Check | Finds | Doesn't find |
|---|---|---|
| Job status | Failed or missed backups | Anything about restoring |
| Integrity check | Damaged backup files | Corrupt data that was already corrupt when it was backed up |
| Boot test | Machines that don't start | Wrong or missing application data |
| Application test | Broken databases and services | Whether the full recovery is fast enough |
| Recovery test | Missing steps, people, access, time | |

Automate the first three. Plan the last two, because they need people.

---

## Veeam

| Method | What it does |
|---|---|
| **Health check** (job setting) | Checks the **latest** restore point in the chain with checksums |
| **SureBackup** | Starts VMs from the backup in an isolated lab, then tests them. Can also check the backup files |
| **Veeam Backup Validator** | Checks a backup file on demand, for example after a storage failure or a copy over the network |

```powershell
# On the backup server, in its installation folder: check one VM and write a report
.\Veeam.Backup.Validator.exe /backup:"<job name>" /vmname:<vm> /report:C:\Temp\validation.html /format:html

# List SureBackup sessions
Get-VBRSureBackupSession
```

Turn on mail notifications in the SureBackup job, so you hear about failures without a script.

---

## NetBackup

`bpverify` reads a backup image and compares it with the catalog. It doesn't restore anything. The commands are in `/usr/openv/netbackup/bin/admincmd/`.

```bash
# Preview: which images would be checked?
bpverify -p -client <client> -hoursago 24

# Verify all backups of a client from the last 24 hours
bpverify -client <client> -hoursago 24

# Only full backups
bpverify -client <client> -st FULL -hoursago 168

# One image, by its backup ID
bpverify -backupid <backup-id>
echo "Exit status: $?"
```

- **Exit status 0** means the command succeeded. **Anything else is an error.** Look it up with `bperror -S <status> -r`.
- Without a time, it looks at the last 24 hours only.
- It needs the media and a drive or disk pool, so run it outside the backup window.

---

## Commvault

1. In the CommCell Console, open **Policies → Storage Policies**.
2. Right-click the storage policy, then choose **All Tasks → Run Data Verification**.
3. Choose the jobs, or schedule it on the **Job Initiation** tab.

Don't let it run at the same time as data aging. For deduplicated storage, the quick option only compares the database with the disk and doesn't read the data blocks. Choose the **complete** verification from time to time.

---

## SQL Server

```sql
-- Is the backup complete and readable? This doesn't check the structure of the data
RESTORE VERIFYONLY FROM DISK = N'<path>\<file>.bak' WITH CHECKSUM;

-- The real test: restore under another name on a test server, then
DBCC CHECKDB (N'<restored_db>') WITH NO_INFOMSGS;
```

`WITH CHECKSUM` only works if the backup was also made with it.

---

## Schedule

These are starting points. Check important systems more often.

| How often | What |
|---|---|
| Every day | Look at failed and **missing** jobs, and at systems that no job covers |
| Every week | Integrity check or boot test for the most important systems |
| Every month | Restore random files and one whole machine. Don't choose the easy ones |
| Every quarter | Restore one application with its owner: a database, Active Directory or mail |
| Every year | A full [recovery test](../recovery-testing/index.md), including the copy that attackers can't change |

---

## Restore test, step by step

!!! danger "Always restore to an isolated place"
    A restored server has the same name, address and scheduled jobs as the real one. If it reaches the production network, it can send mail, change data or conflict with the original. Never restore over the original during a test.

1. Choose the system and the restore point. Write down the start time.
2. Restore to a separate network, under another name where possible.
3. Start it and sign in. Use an account that also works without the normal domain.
4. Check the services and the event log.
5. Have the application owner check real data, such as the latest order or a row count.
6. Write down the end time and the age of the data. Compare both with the [targets](../dr-design/index.md).
7. Delete the test copy. Check its name twice first.

---

## Record of a test

```text
System:                 Restore point (date, time):
Backup product and job:
Restored to:
Start:                  Application usable:
Recovery time:          Target:
Age of the data:        Target:
Checked by (owner):     Result: pass / fail
Problems and actions, with owner and date:
```

Report four numbers each month: systems without a backup, job success rate, restore tests passed, and tests that met their time target.

---

## Sources

- Veeam: [health check](https://helpcenter.veeam.com/docs/vbr/userguide/backup_health_check.html) and [Backup Validator](https://helpcenter.veeam.com/docs/vbr/userguide/backup_validator.html)
- NetBackup: [bpverify](https://www.veritas.com/support/en_US/doc/15263389-165221817-0/v14668047-165221817)
- Commvault: [data verification](https://documentation.commvault.com/11.44/commcell-console/getting_started_with_data_verification.html)
- Microsoft: [RESTORE VERIFYONLY](https://learn.microsoft.com/sql/t-sql/statements/restore-statements-verifyonly-transact-sql)

## See also

- [Recovery Testing](../recovery-testing/index.md)
- [Backup Failures](../troubleshooting/backup-failures/index.md)
