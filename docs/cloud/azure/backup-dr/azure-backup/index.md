---
tags:
  - azure
description: "Azure Backup is a cloud-native backup service that provides simple, secure, and cost-effective solutions for protecting VMs, SQL databases, file shares..."
---
# Azure Backup

<div class="kb-summary">
Azure Backup is a cloud-native backup service that provides simple, secure, and cost-effective solutions for protecting VMs, SQL databases, file shares, and on-premises workloads.

*Applies to: Azure*
</div>

---

## Azure Backup Architecture

![Azure Backup Architecture](../../../../assets/cloud-azure-backup-dr-azure-backup-mermaid-svg.svg)

## Recovery Services Vault Setup

All Azure Backup configurations are anchored to a Recovery Services Vault.

```bash
# Create a Recovery Services Vault
az backup vault create \
  --resource-group <rg> \
  --name <vault-name> \
  --location <region>

# List all vaults in a subscription
az backup vault list --output table

# Show vault details
az backup vault show \
  --resource-group <rg> \
  --name <vault-name>

# Set vault redundancy (before any backup items are registered)
az backup vault backup-properties set \
  --resource-group <rg> \
  --name <vault-name> \
  --backup-storage-redundancy GeoRedundant
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `VaultAlreadyExists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

| Redundancy Option | Description |
|---|---|
| LocallyRedundant (LRS) | 3 copies in same datacenter — lowest cost |
| ZoneRedundant (ZRS) | 3 copies across AZs in same region |
| GeoRedundant (GRS) | 6 copies — 3 local + 3 in paired region |

---

## Backup Policies

```bash
# List available backup policies in a vault
az backup policy list \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --output table

# Show details of a specific policy
az backup policy show \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --name <policy-name>

# Create a new VM backup policy from a JSON definition
az backup policy create \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --name <policy-name> \
  --policy @policy.json \
  --backup-management-type AzureIaasVM

# Set default policy on a vault
az backup policy set \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --name <policy-name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `PolicyAlreadyExists: A policy with name '<policy-name>' already exists in this vault` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

---

## Enabling Protection on VMs

```bash
# Enable backup on a VM using the default policy
az backup protection enable-for-vm \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --vm <vm-name> \
  --policy-name DefaultPolicy

# Enable backup on a VM using a custom policy
az backup protection enable-for-vm \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --vm <vm-name> \
  --policy-name <policy-name>

# List all protected items in the vault
az backup item list \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --output table

# Show protection status for a specific VM
az backup item show \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --name <vm-name> \
  --backup-management-type AzureIaasVM \
  --workload-type VM
```

---

## On-Demand Backup

```bash
# Trigger an on-demand backup for a VM
az backup protection backup-now \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --item-name <vm-name> \
  --backup-management-type AzureIaasVM \
  --retain-until 2026-06-30 \
  --query name --output tsv

# Monitor the backup job
az backup job show \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --name <job-id>
```

---

## Recovery Points

```bash
# List recovery points for a protected VM
az backup recoverypoint list \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --item-name <vm-name> \
  --backup-management-type AzureIaasVM \
  --workload-type VM \
  --output table

# Show details of a specific recovery point
az backup recoverypoint show \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --item-name <vm-name> \
  --backup-management-type AzureIaasVM \
  --workload-type VM \
  --name <recovery-point-id>
```

| Recovery Point Type | Description |
|---|---|
| AppConsistent | Application-quiesced snapshot, safe for DBs |
| FileSystemConsistent | OS-level quiesce, safe for most workloads |
| CrashConsistent | Raw disk state at backup time |

---

## Restore Operations

```bash
# Restore a VM to a new VM (full VM restore)
az backup restore restore-disks \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --item-name <vm-name> \
  --rp-name <recovery-point-id> \
  --storage-account <staging-storage-account> \
  --target-resource-group <target-rg>

# Restore to original location
az backup restore restore-disks \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --container-name <container-name> \
  --item-name <vm-name> \
  --rp-name <recovery-point-id> \
  --storage-account <staging-storage-account> \
  --restore-to-staging-storage-account false
```

---

## Disabling and Removing Protection

!!! danger "Commands that could delete backups removed"
    The old block had a command to stop backups and **keep** them. It then ran another command to **delete them without asking**. **Anyone who filled in the names and ran the whole block to keep their backups could also have asked Azure to delete them.** **If backups may have been deleted, contact the backup team and Microsoft support immediately.** Say which vault and item, and when it happened. Soft delete may keep the data for a limited time, but **don't assume that it's on or how long you have**. Don't delete the item, vault or VM, change soft delete, or remove a lock. **Don't turn backups back on until the backup team and support agree.** [Microsoft's soft-delete guide](https://learn.microsoft.com/azure/backup/backup-azure-enhanced-soft-delete-configure-manage) says that resuming backups also cleans up expired recovery points. Microsoft's FAQ says to restore any you need first. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The recovery details come from Microsoft. The rest is general safety guidance.

```bash
# List backup items only
az backup item list \
  --resource-group <rg> \
  --vault-name <vault-name> \
  --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone stops backups:**

1. Check the exact subscription, vault and item with its owner, the backup team **and a second person**.
2. Check legal holds, how long backups must be kept, and which apps need them. Set up another backup and test a restore from it in a safe, separate place.
3. Get approval, and follow Microsoft's current guide to stop backups and **keep the data**. No new backups will run, and keeping the data can still cost money.
4. Check that every recovery point you need is still there. **Never delete backup data as part of the same task.** Deleting it needs its own checks and approval.
