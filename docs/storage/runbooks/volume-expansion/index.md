---
tags:
  - storage
  - operations
description: "Make a disk bigger without downtime: grow it on the storage, let the host see it, then grow the partition and file system on Linux, Windows or VMware."
---
# Storage Volume Expansion Runbook

<div class="kb-summary">
Make a disk bigger, from the storage up to the file system. In the right order it works without downtime.

*Applies to: Linux, Windows Server and VMware vSphere, with any block storage*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Storage:\nmake the LUN bigger"
b: "2. Host:\nsee the new size"
c: "3. Partition or LVM,\nif there is one"
e: "4. File system\nor datastore"
a -> b -> c -> e
```
!!! danger "There is no way back"
    You can make a LUN bigger, but **not smaller again** without losing data. So check the disk and the size twice.

## Before you begin

- [ ] Change is approved
- [ ] A backup exists, and somebody has **tested** a restore
- [ ] The storage pool has enough free space, also for snapshots
- [ ] **The right disk:** serial number or WWN is the same on the host and on the storage
- [ ] All paths are healthy
- [ ] **Replicated or in a cluster?** Read the storage guide first. Often both sides must grow, in a fixed order
- [ ] VMware: the virtual machine has **no snapshot**

Write down the sizes now:

```bash
# Linux
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,WWN
df -hT
sudo multipath -ll
```

```powershell
# Windows
Get-Disk | Select-Object Number, FriendlyName, SerialNumber, UniqueId, Size
Get-Partition | Select-Object DiskNumber, PartitionNumber, DriveLetter, Size
```

## 1. Make the LUN Bigger

Use the guide of your storage:

- [NetApp ONTAP](../../products/netapp/ontap/operations/procedures.md)
- [Dell Unity](../../products/dell/unity/operations/procedures.md)
- [Dell PowerMax: read this first](../../products/dell/powermax/operations/procedures.md#before-any-powermax-change)
- [Pure FlashArray](../../products/pure/flasharray/operations/procedures.md)

**Never unmap the LUN** from the host to get rid of an error. The host loses its disk.

## 2. Let the Host See It

=== "Linux"

    Every disk has several **paths**, such as `sdb` and `sdc`. **Each one** must be read again:

    ```bash
    # Which paths belong to the disk?
    sudo multipath -ll <mpath-name>
    # Repeat for every path in the list
    echo 1 | sudo tee /sys/block/<sdX>/device/rescan
    # Do all paths show the new size?
    lsblk /dev/<sdX>
    # Only then
    sudo multipathd resize map <mpath-name>
    sudo multipath -ll <mpath-name>
    ```

    One path still shows the old size? **Stop**, and find out why. Source: [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-resizing_an_online_multipath_device)

    !!! note "The old version of this page used another command"
        Writing `- - -` into `scan` looks for **new** disks. It doesn't make a known disk bigger.

=== "Windows"

    ```powershell
    Update-HostStorageCache
    Get-Disk -Number <n> | Select-Object Number, SerialNumber, Size, LargestFreeExtent
    ```

=== "VMware"

    Right-click the **cluster** → *Storage* → *Rescan Storage*. All hosts that use the datastore must see the new size **before** you go on.

## 3. and 4. Linux

First look what is on the disk: `lsblk /dev/mapper/<mpath-name>`

**LVM directly on the disk** (most common):

```bash
sudo pvresize /dev/mapper/<mpath-name>
sudo vgs
# Example: 50 GB more. -r also grows the file system
sudo lvextend -r -L +50G /dev/<vg>/<lv>
```

**LVM or a file system on a partition:** the partition comes first. On a normal disk, such as in a virtual machine:

```bash
# Shows only what it would do
sudo growpart --dry-run /dev/<sdX> <number>
sudo growpart /dev/<sdX> <number>
```

After that `pvresize` with LVM, or the file system without LVM.

**No LVM:** grow the file system while it's mounted:

| File system | Command |
|---|---|
| XFS | `sudo xfs_growfs <mount-point>` |
| ext4 | `sudo resize2fs <device>` |

## 3. and 4. Windows

```powershell
$p = Get-Partition -DriveLetter <letter>
$max = ($p | Get-PartitionSupportedSize).SizeMax
# Is this what you expect, in GB?
$max / 1GB
$p | Resize-Partition -Size $max
```

*No free space*, but the disk is bigger? The free space must be **directly behind** the partition. Often a recovery partition is in between. **Don't just delete it.** Ask the Windows team.

## 3. and 4. VMware Datastore

1. Right-click the datastore → **Increase Datastore Capacity**
2. Choose the device where **Expandable** says **Yes**
3. Choose **Use free space to expand the datastore**

!!! danger "Never choose *Use all available partitions*"
    It formats the disk again, and **everything on it is gone**. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/managing-vsphere-vmfs-datastores/increase-capacity-of-vsphere-vmfs-datastore.html)

*Expandable: No* means that the host doesn't see the new size yet. Go back to step 2.

**Only one virtual machine needs more?** Then you don't need a bigger LUN. *Edit Settings* → make its disk bigger, and do *3. and 4.* inside the machine.

## It Doesn't Work

| You see | Do |
|---|---|
| Old size on the host | read **every** path again, then `multipathd resize` |
| `pvresize` changes nothing | LVM is on a partition. Grow that first |
| `lvextend`: not enough free space | `pvresize` was forgotten |
| `xfs_growfs`: not a mounted file system | use the mount point, not the device |
| Errors in the log, or read-only | **Stop. Change nothing.** Call the storage team |

!!! warning "Repair tools only on an unmounted disk"
    `fsck` is for ext4. XFS needs `xfs_repair`. Both can make things worse, so make a copy first, and get help.

## Verify

- [ ] Right size on the storage, the host and in the file system (`df -h`)
- [ ] All paths are healthy
- [ ] The application owner says that everything works
- [ ] The next backup and the replication are fine

## See also

- [Storage Runbooks](../index.md)
- [iSCSI sessions](../../../networking/protocols/iscsi/sessions/index.md)
