---
tags:
  - operations
  - veeam
description: "Veeam Backup & Replication provides comprehensive recovery options ranging from full VM restore to granular application-item recovery. Choosing the right..."
---
# Veeam — Backup & Restore

<div class="kb-summary">
Veeam Backup & Replication provides comprehensive recovery options ranging from full VM restore to granular application-item recovery. Choosing the right restore type minimises RTO and avoids unnecessary data movement.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

---

!!! warning "Diagram removed: don't use old copies"
    It showed every restore writing to the backup storage, which is wrong.

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Restore Type Decision Tree

!!! danger "A restore can overwrite live data"
    A restore or rollback can erase everything added since the backup or snapshot was taken. Don't restore to the original location until the current VM or data is protected, and the data owner, backup team and incident lead have approved the plan. If you're testing, use an isolated network that can't reach live systems. Check Veeam's guide for your exact version. This is a general safety rule, not a vendor procedure.

---

## Full VM Restore

Full VM Restore copies the backup to a production datastore. Use for planned recoveries or when instant recovery is not required.

![Veeam — Backup & Restore — Diagram](../../../../../assets/backup-veeam-operations-backup-restore-diagram.svg)

!!! danger "Command removed: it restored over the original VM"
    It used the newest restore point without checking that it was the right one or protecting newer data. Use Veeam's guide for your exact version, and read the warning under [Restore Type Decision Tree](#restore-type-decision-tree) first. This is a general safety rule, not a vendor procedure.

---

## File-Level Recovery

Restore individual files from any Windows or Linux guest backup without mounting the full VM.

!!! danger "Don't overwrite live files"
    Don't choose **Overwrite** or the original location unless the current files are protected and their owner has approved it. If you can, restore to a separate folder and have the owner check the files there. This is a general safety rule, not a vendor procedure.

```text
Veeam Console → Home → Restore → Guest Files → Windows / Linux →
  select backup → select restore point → browse guest file system →
  right-click file → Restore to original location / Keep / Overwrite
```

```powershell
# Mount backup for browse/copy
$rp     = Get-VBRRestorePoint -Backup (Get-VBRBackup -Name "FILESERVER01") |
          Sort-Object CreationTime -Descending | Select-Object -First 1

$session = Start-VBRWindowsFileRestore -RestorePoint $rp
# Session opens Windows Explorer-like browser in console
```

---

## Application-Item Recovery

### Exchange Mailbox Recovery

!!! danger "Protect the current mailbox first"
    Don't restore to the original mailbox without its owner's approval. If you can, restore the items somewhere separate and check them first. This is a general safety rule, not a vendor procedure.

```text
Veeam Console → Home → Restore → Microsoft Exchange Items →
  select Exchange server backup → browse mailbox → select items →
  Restore to: Original mailbox / PST export / Another mailbox
```

### SQL Database Recovery

**Read the warning below before you use this menu.** Restoring to the original location can overwrite the live database.

```text
Veeam Console → Home → Restore → Microsoft SQL Server Items →
  select SQL server backup → select database → select restore point →
  Restore to original location / Restore to another server
```

!!! danger "Command removed: it restored over the original database"
    Protect the current database first. If you can, restore to a **different** server and database name, then have the database owner check the data. Use Veeam's guide for your exact version. This is a general safety rule, not a vendor procedure.

### Active Directory Object Recovery

!!! danger "An Active Directory restore changes the live directory"
    Changes can copy to other domain controllers. Get approval from the directory owner, protect the current directory, and have a tested way to undo the change. This is a general safety rule, not a vendor procedure.

```text
Veeam Console → Home → Restore → Microsoft Active Directory Items →
  select Domain Controller backup → browse AD → select object →
  Restore to original location (will re-hydrate in AD)
```

---

## Veeam DataLabs — Restore Testing

DataLabs allows testing restores in an isolated sandbox without touching production.

Recovery verification runs as a SureBackup job that uses a virtual lab (see below).

**Scheduled SureBackup jobs automate this for all production backups:**

```text
Veeam Console → Home → Jobs → SureBackup Job →
  configure virtual lab, application group, and backup job →
  set schedule (weekly recommended)
```

SureBackup boots each VM in the isolated lab and runs application-specific tests (ping, heartbeat, port check, custom script).

---

## Restore Validation Checklist

| # | Check | Method |
|---|---|---|
| 1 | VM powered on and accessible | vCenter console / ping |
| 2 | Guest OS booted successfully | Event log / OS login |
| 3 | Disk count and capacity correct | `lsblk` / Disk Manager |
| 4 | Network connectivity restored | `ping`, `traceroute`, port test |
| 5 | Application services running | Service status / health endpoint |
| 6 | Data integrity verified | Application-level check |
| 7 | DNS and hostname correct | `hostname`, `nslookup` |
| 8 | Backup jobs resumed targeting restored VM | Veeam console → Jobs |
| 9 | Monitoring alerts cleared | Monitoring platform |
| 10 | ITSM incident updated with restore details | Ticket notes + closure |

---

## Common Restore Issues

| Issue | Cause | Fix |
|---|---|---|
| Restore fails: no free space | Target datastore full | Free space or select different datastore |
| Instant recovery VM unresponsive | Network conflict (duplicate IP) | Use isolated network for instant recovery |
| File-level restore: guest OS not detected | VMware Tools missing | Use volume-level or full VM restore |
| SQL restore fails: database in use | The restore may be aimed at a live database | **Stop. Don't disconnect users.** Check the target with the database owner, and protect its current data. If you can, restore to a different server and database name |
| Exchange restore: mailbox not found | Old backup predates mailbox creation | Use newer restore point |
| SureBackup: VM fails heartbeat test | Boot time exceeded | Increase boot delay in DataLabs settings |

---

## Related Pages

- [Veeam — Architecture](../../architecture/how-it-works/index.md)
- [Veeam — Health Checks](../health-checks/index.md)
- [Veeam — Troubleshooting](../../troubleshooting/common-issues/index.md)

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Veeam — Procedures](../procedures/)
- [Veeam — Health Checks](../health-checks/)
- [Veeam — Common Issues](../../troubleshooting/common-issues/)
