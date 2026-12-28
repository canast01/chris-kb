---
tags:
  - scenarios
  - vmware
description: "vSphere says that VM disks need consolidation: why it happens, how to consolidate safely, and how to find the file lock when it fails."
---
# VM Snapshot Consolidation Required

<div class="kb-summary">
vSphere says *Virtual machine disks consolidation is needed*. Clean up safely, and find out what left the files behind.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

The snapshot list is empty, but snapshot **files** are still there and in use. The VM works, but the files keep growing.

```d2
direction: right

before: "Now" {
  b1: "Base disk"
  d1: "Delta file 1"
  d2: "Delta file 2\nVM writes here"
  b1 <- d1
  d1 <- d2
}
after: "After consolidation" {
  b2: "Base disk\nVM writes here"
}
before -> after: "Consolidate"
```

!!! danger "Never delete a delta file by hand"
    It contains everything that the VM has written since the snapshot. Without it, that data is lost.

## Why does it happen?

| Cause | Sign |
|---|---|
| **Backup left a disk locked.** The most common one | It starts after a backup. *Failed to lock the file* |
| Too little free space | *There is no more space for virtual disk* |
| Storage was away during a snapshot | It starts after a [storage outage](storage-apd-datastore-inaccessible.md) |

## Step 1: Find all affected VMs

```powershell
Get-VM | Where-Object { $_.ExtensionData.Runtime.ConsolidationNeeded } |
  Select-Object Name, VMHost, PowerState
```

In the vSphere Client: a list of VMs, then add the column **Needs Consolidation**.

## Step 2: Check before you start

- [ ] **No backup job** is running on this VM. Pause it
- [ ] **Free space:** at least 1.5 times the total size of the snapshot files ([KB 392530](https://knowledge.broadcom.com/external/article/392530))
- [ ] A good backup exists
- [ ] A quiet time. It reads and writes a lot, and a busy VM can pause for a moment at the end
- [ ] No other VM on this datastore is being consolidated

How large are the files?

```bash
ls -lh /vmfs/volumes/<datastore>/<vm>/*-delta.vmdk /vmfs/volumes/<datastore>/<vm>/*-sesparse.vmdk
```

One of the two patterns may find nothing. That's normal. On vSAN the files are objects, so use the size in the vSphere Client.

## Step 3: Consolidate

VM → **Snapshots** → **Consolidate** → **OK**.

Then **wait**. Large files take hours. The progress can stand still for a long time, also at 99%. It works as long as the date of the files changes ([KB 316575](https://knowledge.broadcom.com/external/article/316575)).

!!! warning "Don't cancel, and don't switch the VM off or restart its host"

## Step 4: If the file is locked

Find who holds the lock ([KB 314365](https://knowledge.broadcom.com/external/article/314365)):

```bash
vmfsfilelockinfo -p /vmfs/volumes/<datastore>/<vm>/<file>-delta.vmdk
```

It shows the MAC address of a host. From ESXi 8.0 Update 2, the failed task in vCenter shows the owner too.

**Usually it's the backup proxy VM:**

1. Check in the backup software that no job is running for this VM.
2. Open **Edit Settings** of each backup proxy VM. Look for a disk that belongs to **another** VM.
3. Let the backup team remove it there. Choose **remove from the virtual machine**, and **never** *Delete files from datastore*.
4. Consolidate again.

More: [KB 321365](https://knowledge.broadcom.com/external/article/321365), [KB 374141](https://knowledge.broadcom.com/external/article/374141). On vSAN, the lock is found in another way: [KB 326800](https://knowledge.broadcom.com/external/article/326800).

## Step 5: If it still fails

Stop here. **Open a Broadcom case**, and send the VM's `vmware.log` files and the list of files in its folder.

Don't repair the chain by hand with `vmkfstools` or by editing `.vmdk` files. One wrong step loses data. A new clone of the VM, or a restore, is often the safer way. Ask support which one.

## Verify

- [ ] *Needs Consolidation* shows **Not Required**
- [ ] The VM's disks have no `-00000x` in their file name
- [ ] The next backup works, and the warning **doesn't come back**

If it comes back after each backup, the problem is in the backup software. Update it, and open a case with its vendor.

## See also

- [Snapshot Cleanup Runbook](../../operations/runbooks/snapshot-cleanup.md)
- [Datastore full](datastore-full-capacity-alarm.md)
- [Scenarios](index.md)
