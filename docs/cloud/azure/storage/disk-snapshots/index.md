---
tags:
  - azure
description: "Azure Disk Snapshots reference covering Overview, Snapshot Lifecycle, Creating Snapshots, Snapshot vs Full Backup Comparison, Restoring from Snapshot and..."
---
# Azure Disk Snapshots

<div class="kb-summary">
Azure Disk Snapshots reference covering Overview, Snapshot Lifecycle, Creating Snapshots, Snapshot vs Full Backup Comparison, Restoring from Snapshot and 3 more sections.

*Applies to: Azure*
</div>

## Overview

Azure managed disk snapshots capture the full state of a managed disk at a point in time. Incremental snapshots store only changed blocks since the last snapshot, significantly reducing storage costs and copy time. Snapshots are stored as page blobs in Azure Storage and can be used to restore disks or copy across regions.

## Snapshot Lifecycle

![Snapshot Lifecycle](../../../../assets/cloud-azure-storage-disk-snapshots-mermaid-svg.svg)

## Creating Snapshots

```bash
# Full snapshot of a managed disk
az snapshot create \
  --resource-group rg-compute-prod \
  --name "snap-vm01-osdisk-20260507" \
  --source "/subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk" \
  --sku Standard_LRS \
  --location eastus

# Incremental snapshot (recommended — much lower cost)
az snapshot create \
  --resource-group rg-compute-prod \
  --name "snap-vm01-osdisk-20260507-incr" \
  --source "/subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk" \
  --incremental true \
  --sku Standard_LRS

# List all snapshots in a resource group
az snapshot list \
  --resource-group rg-compute-prod \
  --output table

# Show snapshot details including size and incremental chain
az snapshot show \
  --resource-group rg-compute-prod \
  --name "snap-vm01-osdisk-20260507-incr"
```


```text title="Expected output"
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507",
  "location": "eastus",
  "name": "snap-vm01-osdisk-20260507",
  "provisioningState": "Succeeded",
  "resourceGroup": "rg-compute-prod",
  "sku": {
    "name": "Standard_LRS"
  },
  "timeCreated": "2026-05-07T14:32:18.123456+00:00"
}
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507-incr",
  "incremental": true,
  "location": "eastus",
  "name": "snap-vm01-osdisk-20260507-incr",
  "provisioningState": "Succeeded",
  "resourceGroup": "rg-compute-prod",
  "sku": {
    "name": "Standard_LRS"
  },
  "timeCreated": "2026-05-07T14:33:45.654321+00:00"
}
ResourceGroup                Name                                    SourceResourceId                                                                                                                          TimeCreated
--------------------------  ----------------------------------------------  -----------------------------------------------  2026-05-07T14:32:18.123456+00:00
rg-compute-prod             snap-vm01-osdisk-20260507                /subscriptions/a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk  2026-05-07T14:32:18.123456+00:00
rg-compute-prod             snap-vm01-osdisk-20260507-incr            /subscriptions/a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk  2026-05-07T14:33:45.654321+00:00
{
  "diskSizeBytes": 134217728000,
  "id": "/subscriptions/a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507-incr",
  "incremental": true,
  "name": "snap-vm01-osdisk-20260507-incr",
  "provision
```
## Snapshot vs Full Backup Comparison

| Property | Full Snapshot | Incremental Snapshot |
|---|---|---|
| First snapshot size | Full disk size | Full disk size |
| Subsequent sizes | Full disk size again | Changed blocks only |
| Copy speed | Slower (full copy) | Faster (delta only) |
| Storage cost | Higher | Lower |
| Restore capability | From single object | Requires snapshot chain |
| Cross-region copy | Supported | Supported |

## Restoring from Snapshot

```bash
# Create a new managed disk from a snapshot
az disk create \
  --resource-group rg-compute-prod \
  --name "vm01-osdisk-restored" \
  --source "/subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507" \
  --sku Premium_LRS \
  --location eastus

# Swap the OS disk of a stopped VM to the restored disk
az vm stop --resource-group rg-compute-prod --name vm01
az vm update \
  --resource-group rg-compute-prod \
  --name vm01 \
  --os-disk "/subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk-restored"
az vm start --resource-group rg-compute-prod --name vm01
```


```text title="Expected output"
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk-restored",
  "location": "eastus",
  "name": "vm01-osdisk-restored",
  "provisioningState": "Succeeded",
  "sku": {
    "name": "Premium_LRS"
  },
  "timeCreated": "2026-05-07T14:32:18.123456+00:00"
}
Request successful. Waiting for VM to stop...
VM deallocated.
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/virtualMachines/vm01",
  "name": "vm01",
  "osProfile": {
    "computerName": "vm01"
  },
  "storageProfile": {
    "osDisk": {
      "id": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/disks/vm01-osdisk-restored",
      "name": "vm01-osdisk-restored"
    }
  }
}
VM starting...
VM running.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The resource with id /subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507 does not exist.` | Verify the snapshot name and subscription ID match an existing snapshot using `az snapshot list --resource-group rg-compute-prod`. |
    | `The VM 'vm01' cannot have its OS disk updated while it is in the running state.` | Ensure the VM is fully deallocated before updating the OS disk by running `az vm deallocate --resource-group rg-compute-prod --name vm01`. |
## Cross-Region Snapshot Copy

```bash
# Copy a snapshot to another region
az snapshot create \
  --resource-group rg-compute-dr \
  --name "snap-vm01-osdisk-20260507-westus" \
  --source "/subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507" \
  --location westus2 \
  --sku Standard_LRS \
  --copy-start true

# Check copy status
az snapshot show \
  --resource-group rg-compute-dr \
  --name "snap-vm01-osdisk-20260507-westus" \
  --query "completionPercent"
```


```text title="Expected output"
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourceGroups/rg-compute-dr/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507-westus",
  "location": "westus2",
  "name": "snap-vm01-osdisk-20260507-westus",
  "provisioningState": "Succeeded",
  "resourceGroup": "rg-compute-dr",
  "sku": {
    "name": "Standard_LRS",
    "tier": "Standard"
  },
  "timeCreated": "2026-05-07T14:32:18.123456+00:00",
  "type": "Microsoft.Compute/snapshots"
}
100
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The resource with id /subscriptions/<sub-id>/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507 could not be found.` | Verify the source snapshot name and resource group exist in the source region using `az snapshot list --resource-group rg-compute-prod`. |
    | `The provided location 'westus2' is not a valid location for the subscription.` | List available regions with `az account list-locations --query "[].name"` and use a valid region name. |
    | `The resource group 'rg-compute-dr' does not exist.` | Create the target resource group first with `az group create --name rg-compute-dr --location westus2`. |
## Snapshot Retention and Cleanup

!!! danger "Snapshot delete commands removed"
    The old block listed snapshots more than 30 days old. It then deleted one named snapshot, and **every snapshot in the resource group created before a fixed date, without asking**. That could include some the check never listed. **If someone used it, check the Azure activity log with the cloud and backup teams straight away.** If anything is missing, contact Microsoft support immediately. Don't delete the original disks, other snapshots or backups, or try to undo it yourself. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# List snapshots only. This doesn't show whether one is safe to delete
az snapshot list \
  --resource-group <resource-group> \
  --query "[].{name:name, created:timeCreated}" \
  --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes a snapshot:**

1. Check its exact ID, subscription, resource group and source disk with its owner **and a second person**. **An old date, or a missing source disk, doesn't make it safe to delete.**
2. Check backups, restore points, copies, images, automation, locks and legal holds. If a backup service made it, have the backup team manage it there.
3. Check for another good copy that doesn't depend on it. Have the backup team test a restore in a safe, separate place.
4. If anything still needs it or you aren't sure, **keep it**. If not, get approval and follow Microsoft's current guide for **one snapshot at a time**. Never use a loop or skip the confirmation.

## Snapshot Costs

```bash
# Get snapshot storage used (bytes)
az snapshot show \
  --resource-group rg-compute-prod \
  --name "snap-vm01-osdisk-20260507-incr" \
  --query "{name:name, diskSize:diskSizeGB, incrementalSizeGB:incrementalSnapshotFamilyId}" \
  --output json
```


```text title="Expected output"
{
  "name": "snap-vm01-osdisk-20260507-incr",
  "diskSize": 128,
  "incrementalSizeGB": null
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507-incr' under resource group 'rg-compute-prod' was not found.` | Verify the snapshot name and resource group name are correct with `az snapshot list --resource-group rg-compute-prod`. |
    | `AuthorizationFailed: The client 'user@example.com' with object id 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx' does not have authorization to perform action 'Microsoft.Compute/snapshots/read' over scope '/subscriptions/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx/resourceGroups/rg-compute-prod/providers/Microsoft.Compute/snapshots/snap-vm01-osdisk-20260507-incr'.` | Ensure your Azure account has at least Reader role on the resource group or subscription. |
Snapshot storage pricing reference:

| SKU | Price Tier | Notes |
|---|---|---|
| Standard_LRS | Low | Locally redundant; suitable for backups |
| Standard_ZRS | Medium | Zone-redundant; higher availability |
| Premium_LRS | Higher | Required if source disk is Premium |
