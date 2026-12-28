---
tags:
  - scenarios
  - vmware
description: "Move running VMs to another datastore, then remove the old datastore without losing files."
---
# Storage vMotion / Datastore Migration

<div class="kb-summary">
Move VMs to another datastore while they run, then retire the old datastore safely.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

The VMs keep running, but the storage has more work to do. Move a small VM first, then the rest in groups.

```d2
direction: right

a: "Check space,\nsnapshots, disks"
b: "Move one\ntest VM"
c: "Move the rest\nin groups"
d: "Datastore\nreally empty?"
e: "Unmount,\nthen detach"

a -> b -> c -> d -> e
```

## Before you begin

- **Access:** a host that sees **both** datastores
- **Timing:** not during backups
- **Backup:** a recent one for each VM
- **Tell** the storage and backup teams. Backup jobs that use the datastore's name need a change

## Step 1: Check

```powershell
Get-Datastore '<old>','<new>' | Select-Object Name, Type, FreeSpaceGB, CapacityGB
Get-Datastore '<old>' | Get-VM | Get-HardDisk |
  Select-Object Parent, Name, CapacityGB, StorageFormat, Persistence, DiskType
Get-Datastore '<old>' | Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeGB
```

| Check | Why |
|---|---|
| Free space on the new datastore | It must hold all disks, plus the swap files, and room to grow. On vSAN, count **all copies** |
| Snapshots | Remove old ones first: [Snapshot Cleanup](../../operations/runbooks/snapshot-cleanup.md) |
| Persistence | Disks must be *Persistent*, or RDMs |
| Raw disks (RDM) | With *physical* mode, only the small mapping file moves. The data stays on its LUN |
| VMware Tools | Not possible while Tools is being installed |

Source: "Storage vMotion Requirements and Limitations" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## Step 2: Move one VM

1. Right-click the VM, then **Migrate → Change storage only**.
2. Select the new datastore, and the **storage policy**. On vSAN, don't leave this to the default without checking.
3. Keep the disk format, unless you want to change it. A thin disk stays thin if you choose *Same format as source*.
4. Test the application, and note how long it took. Now you can plan the rest.

## Step 3: Move the rest

vSphere limits this by itself. The others wait:

| Limit | Storage vMotions at once |
|---|---|
| For each host | 2 |
| For each datastore | 8 |

Start with fewer, one after the other:

```powershell
$target = Get-Datastore '<new>'
foreach ($name in 'vm1','vm2','vm3') {
  Move-VM -VM (Get-VM $name) -Datastore $target -ErrorAction Stop
}
```

It stops at the first error, so you can look at it. Use a list of names that you have checked, not *all VMs*.

Watch the latency in `esxtop` (press `u`, `DAVG/cmd`). If other VMs become slow, pause.

## If it fails

The VM keeps running from the old datastore. Look in the `vmware.log` of the VM.

| Error or sign | Do this |
|---|---|
| Times out, and the VM has **many disks** | Move the disks in smaller groups, or raise `fsr.maxSwitchoverSeconds` while the VM is off ([KB 1010045](https://knowledge.broadcom.com/external/article/1010045)) |
| *Failed to copy one or more disks*, *Disk transfer rate slow* | Storage or SAN problem. Give the log to the storage team ([KB 431786](https://knowledge.broadcom.com/external/article/431786)) |
| *exceeded the maximum switchover time* | Slow storage. Try at a quiet time ([KB 314376](https://knowledge.broadcom.com/external/article/314376)) |
| Very slow, with VAAI | The array does the copy, so look there ([KB 424090](https://knowledge.broadcom.com/external/article/424090)) |

Files can be left behind on the **new** datastore. Check carefully that no VM uses them before you delete anything.

## Step 4: Retire the old datastore

An empty VM list does **not** mean that the datastore is empty. Open **Datastore → Files**, and look for:

- [ ] Templates and ISO images
- [ ] Disks without a VM. Ask who owns them
- [ ] Logs, scratch and core dump folders of the hosts (`.locker`, `vmkdump`)
- [ ] vCenter or NSX backups, and content libraries

Then:

1. Remove it from its datastore cluster, and switch off Storage I/O Control for it.
2. Check that **HA doesn't use it** for heartbeats: **Cluster → Configure → vSphere Availability → Heartbeat Datastores**. If it does, unmounting can make a host fail and restart its VMs.
3. **Unmount** it from all hosts.
4. **Wait some days.** If somebody misses something, you can mount it again.
5. **Detach** the device on every host. Only then may the storage team remove the LUN.

!!! danger "Unmount and detach before the LUN goes away"
    If the storage team removes a LUN that is still in use, hosts can hang: [Storage APD](storage-apd-datastore-inaccessible.md). Don't choose *Delete Datastore*. That destroys the data at once.

## Verify

- [ ] Every VM is on the new datastore, with the right storage policy, and *Compliant*
- [ ] The applications work
- [ ] The backup of each VM worked once from the new datastore
- [ ] No host shows a dead path

## See also

- [Datastore full](datastore-full-capacity-alarm.md)
- [vMotion failing](vmotion-failing.md)
- [Storage Path Validation](../../operations/runbooks/storage-path-validation.md)
- [Scenarios](index.md)
