---
tags:
  - storage
  - operations
description: "| Field | Value | |---|---| | Risk | Medium | | Approval | Change ticket required; confirm array pool capacity before expanding | | Estimated time | 20–40..."
---
# Storage Volume Expansion Runbook

<div class="kb-summary">
| Field | Value | |---|---| | Risk | Medium | | Approval | Change ticket required; confirm array pool capacity before expanding | | Estimated time | 20–40 minutes | | Impact | No downtime for online expansion; brief I/O pause during partition resize on some platforms |
</div>

| Field | Value |
|---|---|
| Risk | Medium |
| Approval | Change ticket required; confirm array pool capacity before expanding |
| Estimated time | 20–40 minutes |
| Impact | No downtime for online expansion; brief I/O pause during partition resize on some platforms |

```d2
direction: down

plan: "Check the exact volume, host and free space\nGet approval" {shape: rectangle}
safe: "Is there a tested backup, and have you checked\nreplication, snapshots and clusters?" {shape: diamond}
help: "Don't expand it\nGet help from the storage team" {shape: rectangle}
grow: "Expand the storage with the vendor's guide" {shape: rectangle}
host: "Rescan on the host\nCheck that it's the right disk and size" {shape: rectangle}
right: "Is everything correct?" {shape: diamond}
fs: "Expand the partition and file system\nChoose the steps for your system" {shape: rectangle}
check: "Have the data owner check the data" {shape: rectangle}
stop: "Stop. Don't shrink anything\nProtect the data and get help" {shape: rectangle}

plan -> safe
safe -> help: "No or not sure"
safe -> grow: "Yes"
grow -> host -> right
right -> stop: "No or not sure"
right -> fs: "Yes"
fs -> check
```

*This is a general safety rule, not a vendor procedure.*

## Process Flow

**Dell PowerMax (Solutions Enabler):**
!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](../../products/dell/powermax/operations/procedures.md#before-any-powermax-change)
    and Dell's guide for your version** instead.

**Dell Unity:**

!!! danger "Unity expansion command removed"
    Its path isn't in Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026). Other versions weren't checked. **Don't unmap the LUN from hosts to clear an error**, because that can cut them off. Check the exact LUN, free space, and any replication or snapshots. Make sure there's a tested backup, then use Unisphere or Dell's guide for your version. The safety advice is general guidance, not a Dell procedure.

## Step 2 — Rescan Storage on the Host

**Linux:**
```bash
# Rescan all SCSI hosts
for host in /sys/class/scsi_host/host*/; do
    echo "- - -" > "${host}scan"
done

# Or target specific HBA
echo 1 > /sys/class/scsi_device/<H:B:T:L>/device/rescan

# Refresh multipath and confirm new size
multipathd reconfigure
multipath -ll
```

**Windows:**
```powershell
Update-HostStorageCache
Get-Disk | Where-Object { $_.OperationalStatus -eq 'Online' } | Select Number, Size
```

## Step 3a — Resize Partition

**Linux (if using a raw partition, not LVM):**
```bash
# Identify device
lsblk

# Resize partition (parted)
parted /dev/<device> resizepart <part_number> 100%

# Inform kernel of change
partprobe /dev/<device>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Partition /dev/<device><part_number> is mounted.` | **Stop.** Check its size, WWN or serial number, mounts, LVM and multipath, and ask its owner. Make sure you have a tested backup. Check that the file system and tools support resizing **while it's mounted**. If not, get approved downtime before you unmount anything. Don't use `resize2fs` on XFS. |

**Windows:**
```powershell
$disk = Get-Disk -Number <n>
$part = Get-Partition -DiskNumber $disk.Number -PartitionNumber <pn>
$maxSize = ($part | Get-PartitionSupportedSize).SizeMax
Resize-Partition -DiskNumber $disk.Number -PartitionNumber $part.PartitionNumber -Size $maxSize
```

## Step 3b — Resize Filesystem / LV

**Linux — LVM (most common):**
```bash
# Resize physical volume
pvresize /dev/mapper/<mpathX>

# Extend logical volume to use all free space
lvextend -l +100%FREE /dev/<vg>/<lv>

# Resize filesystem (online, no unmount needed)
resize2fs /dev/<vg>/<lv>       # ext4
xfs_growfs /mount/point         # xfs (use mountpoint, not device)
```

**Linux — no LVM:**
```bash
resize2fs /dev/<device><part>   # ext4
xfs_growfs /mount/point          # xfs
```

## Step 4 — Validate

```bash
df -h                    # confirm new filesystem size
lsblk                    # confirm partition layout
multipath -ll            # confirm all paths still healthy
```

Write a test file to confirm the new space is accessible:
```bash
dd if=/dev/zero of=/mount/point/test.tmp bs=1M count=1024 oflag=direct && rm /mount/point/test.tmp
```

## Rollback

Online expansion of a LUN/partition/filesystem is **not reversible** without a rebuild. If something goes wrong:

1. Do not attempt to shrink — this risks data corruption
2. If partition resize failed mid-way, run `fsck` before mounting
3. If the filesystem is corrupt after resize, restore from backup

## Common Issues

| Issue | Check | Action |
|---|---|---|
| Rescan shows old size | Multipath not refreshed | Run `multipathd reconfigure` then re-check |
| `pvresize` shows no change | Device path wrong | Verify `/dev/mapper/` path with `multipath -ll` |
| `lvextend` fails — no free space | PV size not updated | Run `pvresize` first |
| XFS won't grow | Mounted read-only | Remount read-write; XFS requires online mount to grow |
| Windows disk shows unallocated space | Partition not extended | Use `Resize-Partition` |

## Checklist

- [ ] Array pool capacity confirmed sufficient
- [ ] Host multipath healthy (all paths)
- [ ] LUN expanded on array
- [ ] Host rescan completed
- [ ] Host sees new raw size
- [ ] Partition resized (if applicable)
- [ ] LV extended (if LVM)
- [ ] Filesystem grown
- [ ] `df -h` shows new capacity
- [ ] Test write successful
- [ ] CMDB / capacity tracking updated
- [ ] Change ticket closed

## See also

- [Storage Runbooks](../index.md)
