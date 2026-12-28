---
tags:
  - operations
description: "How to find out why a VM backup failed, fix it, and run it again."
---
# VMware Backup Failure Runbook

<div class="kb-summary">
A VM backup failed or didn't run. Find the step that failed, fix it, and run it again.

*Applies to: Image backups of vSphere VMs, any backup product*
</div>

Most image backups work in the same steps. The error tells you which step failed.

```d2
direction: right

j: "Backup job\nstarts"
v: "Logs in\nto vCenter"
s: "Takes a\nsnapshot"
r: "Reads the disks\nthrough a proxy"
w: "Writes to\nthe repository"
d: "Removes the\nsnapshot"

j -> v -> s -> r -> w -> d
```

## Before you begin

- **Access:** the backup console, and read access to vCenter
- **How long since the last good backup?** If it's longer than the business accepts, tell the VM's owner **now**
- **Don't delete old backups** to make space without the backup team's approval

## Step 1: One VM, or many?

- **Many VMs:** look at what they share: vCenter, proxy, repository, network, password
- **One VM:** look at the VM: snapshot, disks, VMware Tools

Note the VM, the job, the exact error and the time.

## Step 2: Find the failed step

| Failed step | Check |
|---|---|
| Login to vCenter | Is vCenter up? Password expired? Permissions changed? [New certificate](certificate-rotation.md)? |
| Take the snapshot | Free space, unsupported disks, VMware Tools: [VM Snapshot](vm-snapshot.md) |
| Read the disks | Is the proxy on? Can it reach the ESXi hosts and the storage? |
| Write | Is the repository full or offline? |
| Remove the snapshot | See step 3 |
| Didn't run at all | Schedule, licence, job disabled, or the job before it was too slow |

## Step 3: Look for leftover snapshots

A failed job can leave its snapshot behind. It grows until the datastore is full.

1. Check the VM's **Snapshots** tab, also for *Consolidation is required*.
2. Make sure that no backup job is running for this VM.
3. Clean up in the backup product if it can. If not, follow [Snapshot Cleanup](snapshot-cleanup.md).

## Step 4: Run it again

Run the job for **one** VM first. If it works, run the rest. Watch the load, because you're probably outside the backup window.

## Verify

- [ ] The new backup is complete, without warnings
- [ ] No snapshot is left on the VM
- [ ] A test restore of one file works
- [ ] The ticket has the cause and the fix

## If it keeps failing

Send the backup vendor the job log, the exact error and the time. Send Broadcom the [vCenter and host logs](evidence-collection.md) if the snapshot itself fails.

## See also

- [Backup coverage](../../reference/inventory/backup-coverage.md)
- [VM Snapshot Runbook](vm-snapshot.md)
- [Runbooks](index.md)
