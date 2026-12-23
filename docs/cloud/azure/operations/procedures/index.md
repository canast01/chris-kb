---
tags:
  - azure
  - operations
description: "Azure procedures: prepare a change, stop, start and resize a VM, make a disk larger, add a disk, move resources, open a port for a limited time, and retire a server."
---
# Azure — Procedures

<div class="kb-summary">
The tasks that come up again and again, each with its risk, the commands and the way back.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Prepare:\nsnapshot, state"
c: "Change"
t: "Test"
ok: "Done"
b: "Go back"

p -> c -> t
t -> ok: "works"
t -> b: "doesn't work"
```

## Before you begin

- Role *Contributor* for the resource group.
- For production: a change with time, owner and a way back **in writing**.
- If your company builds with Bicep or Terraform, make the change **there**. Otherwise the next run undoes it.

## Prepare each change

```bash
az account show --query name --output tsv                       # the right subscription?
az lock list --resource-group <rg> --output table               # does a lock block it?
bash azure-compare.sh before <subscription-id> <rg>             # note the state
```

The script is in [Scripts](../scripts/index.md#3-before-and-after-a-change). For changes to a disk or system, also a snapshot:

```bash
disk=$(az vm show --resource-group <rg> --name <vm> --query storageProfile.osDisk.managedDisk.id --output tsv)
az snapshot create --resource-group <rg> --name snap-<vm>-before --source "$disk" --incremental true
```

A snapshot of a running VM is like after a power cut. For databases use [Azure Backup](../../backup-dr/azure-backup/index.md).

## Stop and start a VM

```bash
az vm deallocate --resource-group <rg> --name <vm>     # off, no computing costs
az vm start --resource-group <rg> --name <vm>
```

- **Not `az vm stop`:** then the VM is off but still costs money.
- After `deallocate`, a *dynamic* public address and everything on the temporary disk (`D:` or `/mnt`) are gone.
- If the region is full, the VM may not start again (`AllocationFailed`). For important servers use a [capacity reservation](../../compute/virtual-machines/index.md).

## Change the size

```bash
az vm list-vm-resize-options --resource-group <rg> --name <vm> --output table
az vm resize --resource-group <rg> --name <vm> --size Standard_D4s_v5
```

**The VM restarts.** If the size isn't in the list: `deallocate`, resize, start. On Windows, you can't change between sizes with and without a temporary disk. Way back: the same command with the old size.

## Make a disk larger

```bash
az disk update --resource-group <rg> --name <disk> --size-gb 256
```

- **It can never be made smaller again.**
- Many data disks grow while the VM runs. If you get an error, `deallocate` first.
- Then enlarge the partition in the system: Windows `Resize-Partition`, Linux `growpart` and `resize2fs` or `xfs_growfs`.

## Add a disk

```bash
az vm disk attach --resource-group <rg> --vm-name <vm> --name <new-disk> --new --size-gb 128 --sku Premium_LRS
```

In Linux put it into `/etc/fstab` with its **UUID** and `nofail`. Names such as `/dev/sdc` can change at a restart, and without `nofail` the server then doesn't start.

## Open access for a limited time

Better than a permanent rule: [JIT access](../../security/index.md) or [Bastion](../../networking/index.md). If it has to be a rule, then with an end date in the name:

```bash
az network nsg rule create --resource-group <rg> --nsg-name <nsg> --name temp-until-20270115 --priority 210 \
  --direction Inbound --access Allow --protocol Tcp --source-address-prefixes <your-address>/32 --destination-port-ranges 443
```

## Move to another resource group

First only check. This changes nothing:

```bash
az resource invoke-action --action validateMoveResources --ids "/subscriptions/<subscription-id>/resourceGroups/<source>" \
  --request-body '{"resources": ["<resource-id>"], "targetResourceGroup": "/subscriptions/<subscription-id>/resourceGroups/<target>"}'
```

During the move, both groups are locked for changes, but the resources keep running. The **resource ID changes**: alerts, scripts and roles set directly at the resource have to be made again.

## Retire a server

1. Look in the logs whether anybody still uses it: connections of the last 30 days.
2. Ask the owner in writing.
3. `az vm deallocate`, and wait two to four weeks.
4. Make a last backup, and write down until when it's kept.
5. Only then remove it, with a second person who compares name and subscription. Think of disks, network card, address, DNS, alerts and rights too.

## Verify

```bash
az vm get-instance-view --resource-group <rg> --name <vm> --query "instanceView.statuses[].displayStatus" --output tsv
bash azure-compare.sh after <subscription-id> <rg>
```

Expected: `Provisioning succeeded` and `VM running`, and only the differences you wanted. Then test the application itself.

## Sources

- [Resize](https://learn.microsoft.com/azure/virtual-machines/sizes/resize-vm)
- [Expand disks](https://learn.microsoft.com/azure/virtual-machines/linux/expand-disks)
- [Move resources](https://learn.microsoft.com/azure/azure-resource-manager/management/move-resource-group-and-subscription)
- [States and costs](https://learn.microsoft.com/azure/virtual-machines/states-billing)

## See also

- [Azure Virtual Machines](../../compute/virtual-machines/index.md)
- [Azure — Backup & Restore](../backup-restore/index.md)
