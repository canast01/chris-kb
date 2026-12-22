---
tags:
  - azure
  - storage
description: "Azure managed disks: Ultra, Premium v2, Premium, Standard SSD and HDD compared, find out what limits the speed, make a disk bigger, and find unused disks."
---
# Azure Managed Disks

<div class="kb-summary">
A managed disk is the drive of a VM. Type and size decide the speed, and the VM has its own limit too.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

app: "Application"
vm: "VM limit"
d: "Disk limit"
s: "Storage"

app -> vm -> d -> s
```

The smaller limit counts. A fast disk on a small VM isn't fast.

## Types

| Type | Largest size | IOPS up to | MB/s up to | For |
|---|---|---|---|---|
| Ultra | 64 TiB | 400,000 | 10,000 | The largest databases |
| Premium SSD v2 | 64 TiB | 80,000 | 2,000 | Databases. You choose size and speed separately |
| Premium SSD | 32 TiB | 20,000 | 900 | Production, system disks |
| Standard SSD | 32 TiB | 6,000 | 750 | Test, web servers |
| Standard HDD | 32 TiB | 2,000 | 500 | Rarely used data |

- Premium SSD, Standard SSD and HDD get faster with size. A larger disk is sometimes the cheapest way to more speed.
- **Premium SSD v2 and Ultra** can't be a system disk, and have no host cache. Not every VM and region supports them.
- Premium SSD v2 includes 3,000 IOPS and 125 MB/s.

!!! warning "System disks on Standard HDD end on September 8, 2028"
    Azure then changes them to Standard SSD. Do it yourself earlier, at a time that suits you.

```bash
az disk list --query "[?sku.name=='Standard_LRS' && osType!=null].{name:name, group:resourceGroup, vm:managedBy}" --output table
```

## What limits the speed?

```bash
VM=$(az vm show --resource-group <rg> --name <vm> --query id --output tsv)
az monitor metrics list --resource "$VM" --interval PT5M --aggregation Average \
  --metric "Data Disk IOPS Consumed Percentage" "Data Disk Bandwidth Consumed Percentage" \
           "VM Uncached IOPS Consumed Percentage" "VM Uncached Bandwidth Consumed Percentage" \
  --query "value[].{metric:name.value, highest:max(timeseries[0].data[?average!=null].average)}" --output table
```

This shows the last hour. With several data disks, the value is the average of all of them. In the portal, split it by **LUN** to see each disk.

| Near 100% | Solution |
|---|---|
| Disk | Faster or larger disk, or several disks together |
| VM | Larger VM. A faster disk doesn't help |
| Neither, still slow | Look inside the server: waiting time, memory, the application |

**Cache:** "ReadOnly" for data that's read a lot. "None" for database logs. "ReadWrite" only for the system disk, because written data can be lost if the server fails. Changing the cache of a disk interrupts the access to it for a moment.

## Make a disk bigger

1. **Take a [snapshot](../disk-snapshots/index.md)** or check the last backup.
2. Is a stop necessary? Yes for system disks, for shared disks, and if a Premium SSD, Standard SSD or HDD disk of at most 4 TiB grows beyond 4 TiB. Otherwise it often works while the VM is running.
3. Make it bigger. **It can't be made smaller again.**

```bash
az disk update --resource-group <rg> --name <disk> --size-gb 512
```

4. In the server, make the partition and the file system bigger.

```bash
# Linux. Look first which disk and which file system it is
lsblk -f
sudo growpart /dev/sdc 1         # only if there's a partition
sudo xfs_growfs /data            # XFS: the folder
sudo resize2fs /dev/sdc1         # ext4: the device
```

```powershell
# Windows
Update-HostStorageCache
$max = (Get-PartitionSupportedSize -DriveLetter F).SizeMax
Resize-Partition -DriveLetter F -Size $max
```

Names such as `/dev/sdc` can change after a restart. Use the UUID in `/etc/fstab`, with `nofail`.

## Unused disks

If you delete a VM, its disks can remain and cost money.

```bash
az disk list --query "[?diskState=='Unattached'].{name:name, group:resourceGroup, GB:diskSizeGB, since:lastOwnershipUpdateTime || LastOwnershipUpdateTime}" --output table
```

Unattached doesn't mean useless. Ask the owner, take a snapshot, wait some weeks, and only then delete the disk.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| New size isn't visible in the server | Not read again yet | Windows: `Update-HostStorageCache`. Linux: `sudo sh -c 'echo 1 > /sys/class/block/sdc/device/rescan'` |
| Azure refuses the new size | Stop needed | `az vm deallocate` |
| Disk can't be attached | Different zone, or the VM has no more places | Check zone and VM size |
| Fast at first, then slow | Burst credit is used up | Larger disk |
| VM doesn't start after detaching a disk | Entry in `/etc/fstab` without `nofail` | Serial console |

## Sources

- [Disk types](https://learn.microsoft.com/azure/virtual-machines/disks-types)
- [Disk metrics](https://learn.microsoft.com/azure/virtual-machines/disks-metrics)
- [Make disks bigger: Linux](https://learn.microsoft.com/azure/virtual-machines/linux/expand-disks)
- [Make disks bigger: Windows](https://learn.microsoft.com/azure/virtual-machines/windows/expand-os-disk)
- [End of HDD system disks](https://learn.microsoft.com/azure/virtual-machines/disks-hdd-os-retirement)

## See also

- [Disk commands](../../cli-reference/disks/index.md)
- [Disk Snapshots](../disk-snapshots/index.md)
