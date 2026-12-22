---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Test Azure restores: prepare a separate network, restore a VM without disturbing the real one, check it, clean up, and keep a record."
---
# Restore Testing

<div class="kb-summary">
A backup is only good if the restore works. Test it regularly, and write down how long it took.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

b: "Backup"
n: "Separate network\n(no way to the real one)"
t: "Check:\nstart, data, program"
r: "Write down\nthe time"
c: "Clean up"

b -> n -> t -> r -> c
```

## How often?

| System | Test |
|---|---|
| Important (money, customers) | Every three months |
| Others | Once a year, or a sample |
| After large changes | Always |

Take a different server each time, and sometimes an **old** backup, not only yesterday's.

## Before you begin

- A virtual network **without** any connection: no peering, no VPN, no way to the internet.
- A resource group only for the test, for example `rg-restore-test`.
- Room in the quota for the VM.
- Somebody who knows the application and can say whether the data is right.

## Restore as a new VM

In the portal: the vault → **Backup items** → the server → **Restore VM** → **Create new**. Choose the test network. With commands, you restore the disks first:

```bash
date
az backup recoverypoint list --resource-group <rg> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --backup-management-type AzureIaasVM --query "[].{name:name, time:properties.recoveryPointTime}" --output table
az backup restore restore-disks --resource-group <rg> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --rp-name <name> --storage-account <account> --target-resource-group rg-restore-test
az backup job list --resource-group <rg> --vault-name <vault> --operation Restore --status InProgress --output table
```

Then create a VM from the system disk:

```bash
az disk list --resource-group rg-restore-test --query "[].{name:name, system:osType}" --output table
az vm create --resource-group rg-restore-test --name test-<vm> --attach-os-disk <system-disk> --os-type Linux \
  --vnet-name vnet-restore-test --subnet test --nsg "" --public-ip-address ""
```

!!! danger "Never test with 'Replace existing'"
    This changes the disks of the **real** server.

## Only some files

The server → **File recovery** → choose the point → download the program → run it on a computer with the same or a newer system. The backup appears as a drive for 12 hours. Copy the files, and then choose **Unmount disks**.

## Check

| Check | How |
|---|---|
| Does it start? | [Boot Diagnostics](../../compute/boot-diagnostics/index.md) |
| Can I sign in? | [Serial Console](../../compute/serial-console/index.md) or Bastion |
| Are all disks there? | `lsblk`, `df -h`, or Disk Management |
| Does the database start without errors? | For SQL Server: `DBCC CHECKDB` |
| How old is the newest entry? | That's your real RPO |
| Does the owner say it's right? | Ask them, don't guess |

## Write it down

| Entry | Example |
|---|---|
| Server and date of the backup | `web1`, 2026-12-01 |
| Start and end | 09:10 to 10:25 |
| Time allowed | 2 hours |
| Newest data | 30 November, 21:58 |
| Problems | Sign-in with domain user wasn't possible |
| Who checked it | |

The real time in an emergency is longer: finding out, deciding and informing people must be added.

## Clean up

Look at what's in the group. Then delete only this test group in the portal. The portal shows a list and asks for the name of the group. If there's anything in the list that you don't know, stop.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Nobody can sign in | No domain in the test network | Local user, and its password in a vault |
| VM doesn't start | Different generation, or missing driver | Restore with "Create new" in the portal |
| Encrypted VM can't be restored | Key is missing | Restore the key first |
| Takes much too long | Comes from the vault and not from a snapshot | Keep snapshots longer, or smaller disks |

## Sources

- [Restore VMs](https://learn.microsoft.com/azure/backup/backup-azure-arm-restore-vms)
- [Restore files](https://learn.microsoft.com/azure/backup/backup-azure-restore-files-from-vm)
- [Restore with commands](https://learn.microsoft.com/azure/backup/tutorial-restore-disk)

## See also

- [Azure Backup](../azure-backup/index.md)
- [Failover](../failover/index.md)
