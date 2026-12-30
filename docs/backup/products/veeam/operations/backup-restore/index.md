---
tags:
  - veeam
  - operations
description: "Restore files, machines and applications with Veeam, use Instant Recovery, prove backups with SureBackup, and protect the backup server itself."
---
# Veeam — Backup and Restore

<div class="kb-summary">
How to get data back, and how to prove that it works before you need it.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
q: "What's lost?"
f: "Files: file\nrestore"
m: "One machine:\nInstant Recovery"
d: "Machine can wait:\nentire VM restore"
s: "Site: replica or\nsecond copy"
q -> f
q -> m
q -> d
q -> s
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Restore Operator or Backup Administrator
- **Changes:** a restore to the original place **overwrites** data. Each section says so
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Before Every Restore

1. **What happened?** After an attack or a virus, first read [If someone broke in](../../security/hardening/index.md#if-someone-broke-in)
2. Which day is the last good one?
3. Who decides that the current data may be overwritten? **Get that in writing**
4. If you can, restore to a **new** place, and look at it first

## Files

1. **Home > Backups > Disk** > right-click the machine > **Restore guest files**
2. Choose the restore point, and write the reason
3. In the browser, find the file:
    - **Copy To:** to another folder. **The safe choice**
    - **Compare:** shows what's different
    - **Restore > Keep:** puts it back next to the original, with another name
    - **Restore > Overwrite:** replaces the original
4. Close the browser. While it's open, the backup is in use

## Instant Recovery

The machine starts directly from the backup, in a few minutes. It's slower than normal.

1. **Is the original still running? Turn it off first.** Two machines with the same address disturb each other
2. Right-click the machine > **Instant recovery** > **VMware vSphere**
3. Choose the restore point and the target
4. For a test: **don't** select **Connect VMs to network**
5. Check the machine. Then finish with **one** of these, under **Home > Instant Recovery**:

| Choice | Result |
|---|---|
| **Migrate to production** | The machine moves to normal storage, and stays |
| **Stop publishing** | The machine is removed. **All changes since the start are lost** |

!!! warning "Not finished until it's migrated"
    Until then, the machine depends on the mount server and the repository. A restart of either one stops it.

Free space on the mount server: at least the memory of the VM and 200 MB, and more with time. On vSphere 8 and later, it doesn't work for machines with disks on vVols.

## Entire Machine

1. Right-click the machine > **Restore entire VM**
2. Choose:
    - **To a new location:** the original stays. Give it another name. **Add the new VM to a job**
    - **To the original location:** Veeam **turns the original VM off and overwrites its disks**. Disks that aren't in the backup stay as they are
3. *Quick rollback* writes only the changed blocks. **Don't use it after a storage or host failure**, only after a mistake inside the machine

## Databases and Applications

SQL Server, Oracle, PostgreSQL, Active Directory, Exchange and SharePoint have their own **Veeam Explorer**. Right-click the machine > **Restore application items**.

- This needs a backup with application-aware processing
- To go back to an exact minute, the job must also back up the logs
- Restore a database under a **new name** first, and compare

## Replica: Use the Second Machine

| Step | When |
|---|---|
| **Failover now** | The original has failed. Start the replica |
| **Planned failover** | You move on purpose. **Veeam turns the original off by itself.** Don't do that before |
| **Undo failover** | Back to the original. **Changes on the replica are lost** |
| **Permanent failover** | The replica becomes the real machine |
| **Failback**, then **Commit failback** | Changes go back to the original, and you accept the result |

**A failover isn't finished until you choose one of the last three.** For a planned failover, you need the role Backup Administrator, or both Backup Operator and Restore Operator.

## Prove It: SureBackup

SureBackup starts machines from the backup in a closed test network, and checks them.

1. Make a **virtual lab**: **Backup Infrastructure > SureBackup > Virtual Labs**
2. Make an **application group** with what the others need, such as a domain controller
3. Make a **SureBackup job**. Choose **Full recoverability testing**, and select **Perform backup integrity check**
4. Schedule it each week

If you can't build a lab: choose **Backup verification and content scan only**. That finds damaged files, but doesn't prove that the machine starts.

**Twice a year, a person should also restore something by hand**, from the second copy, and write down the time.

## The Backup Server Itself

Main menu > **Configuration Backup**.

- [ ] It's on, and runs each day
- [ ] The target is **not** the backup server
- [ ] **Encryption is on.** Without it, no passwords are saved
- [ ] The password is in your password store
- [ ] Never back up the backup server only with its own job. The snapshot can cut it off from its database

### Get It Back

1. Install the **same or a newer** version on a new server. Version 13 reads configuration backups from 12.3.1 and later
2. Turn off MFA for the account that you use
3. Main menu > **Configuration Backup** > **Restore**. This only works in the console **on the server itself**
4. Choose the mode:
    - **Restore:** the old server is gone or broken. Veeam scans repositories and replicas again
    - **Migrate:** you move to another server. No scan
5. **After this, all capacity tiers are in Sealed mode.** Rescan the scale-out repository, then turn off **Sealed**
6. Set your own registry values again. They aren't in the backup
7. If you use a hardened repository or agents, check that the server is trusted
8. Start one job, and restore one file

**Never let the old and the new server run jobs at the same time.**

## Restore Test Log

| Date | What | From which copy | Time needed | Worked? | Who |
|---|---|---|---|---|---|
| | | | | | |

## See also

- [Recovery Orchestrator and DataLabs](../recovery-orchestrator/index.md)
- [Malware Detection](../../security/malware-detection/index.md)
- [Procedures](../procedures/index.md)
- [Health Checks](../health-checks/index.md)
