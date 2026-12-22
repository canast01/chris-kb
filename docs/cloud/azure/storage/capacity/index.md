---
tags:
  - azure
  - storage
description: "Azure storage capacity: how much is used by account and tier, find the largest containers, full file shares and disks, alerts, and a monthly routine."
---
# Azure Storage — Capacity Monitoring

<div class="kb-summary">
A storage account doesn't fill up like a disk, but the bill grows. File shares and disks can really be full.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

b: "Blobs:\npay for what is used"
f: "File share:\nfixed size"
d: "Disk:\nfixed size"
c: "Watch the cost"
a: "Alert at 80%"

b -> c
f -> a
d -> a
```

## How much is used?

```bash
ID=$(az storage account show --resource-group <rg> --name <account> --query id --output tsv)

# Whole account, in GiB
az monitor metrics list --resource "$ID" --metric UsedCapacity --interval PT1H --aggregation Average \
  --query "value[0].timeseries[0].data[?average!=null] | [-1].average" --output tsv | awk '{printf "%.1f GiB\n", $1/1024/1024/1024}'

# Blobs, one line for each tier
az monitor metrics list --resource "$ID/blobServices/default" --metric BlobCapacity --interval PT1H \
  --aggregation Average --filter "Tier eq '*'" \
  --query "value[0].timeseries[].{tier:metadatavalues[0].value, bytes:(data[?average!=null] | [-1].average)}" --output table
```

- Azure measures this only every hour, and new accounts show nothing for up to a day.
- Metrics are kept for 93 days. To see a longer time, look at the cost analysis or send the metrics to a Log Analytics workspace.
- All accounts together: **Monitor** → **Storage accounts** → **Capacity**.

## Where is the space?

Listing every file is slow and costs money. Use **Blob inventory**: Azure writes a list with size, date, tier and version every day or week. In the portal: the account → **Blob inventory**.

| Often found | Solution |
|---|---|
| Old versions and snapshots | Lifecycle rule with `version` and `snapshot` |
| Soft-deleted files | Shorter time, but at least 7 days |
| Logs and diagnostics | Lifecycle rule |
| Old copies of databases | Ask the owner |
| Uploads that were never finished | Azure removes them after 7 days |

## File shares and disks

These can be full. Then applications stop.

```bash
az storage share-rm list --resource-group <rg> --storage-account <account> \
  --query "[].{name:name, quotaGiB:shareQuota}" --output table
az storage share-rm stats --resource-group <rg> --storage-account <account> --name <share>
az storage share-rm update --resource-group <rg> --storage-account <account> --name <share> --quota <GiB>
```

Azure **can't see how full a disk is inside the VM**. For that you need the Azure Monitor agent, or you look in the server with `df -h` or `Get-Volume`.

## Alerts

| Alert | Limit |
|---|---|
| File share: `FileCapacity` | 80% of the size |
| Disk inside the VM: "Logical Disk % Free Space" | Under 20% |
| Account: `UsedCapacity` | Much more than last month |
| Cost | [Budget](../../cost/index.md) |

How to create an alert: [Monitor & Alerts](../../cli-reference/monitor/index.md).

## Limits

- A storage account can have several petabytes. You reach the number of requests per second earlier. You see that as `503 ServerBusy`, or in **Transactions** with the response type `ServerBusyError`.
- 250 storage accounts in a region for each subscription. You can ask for up to 500.
- For the newest numbers, see Sources.

## Every month

1. The ten accounts with the most data, and the ten that grew most.
2. File shares and disks over 80%.
3. Accounts without any requests for 90 days. Ask the owner.
4. [Unused disks](../managed-disks/index.md#unused-disks) and [old snapshots](../disk-snapshots/index.md#clean-up).
5. Did the lifecycle rules do their work?
6. When will it be full? Free space divided by the growth in a month.

## Sources

- [Monitor Blob Storage](https://learn.microsoft.com/azure/storage/blobs/monitor-blob-storage)
- [Metrics](https://learn.microsoft.com/azure/storage/blobs/monitor-blob-storage-reference)
- [Blob inventory](https://learn.microsoft.com/azure/storage/blobs/blob-inventory)
- [Limits of storage accounts](https://learn.microsoft.com/azure/storage/common/scalability-targets-standard-account)

## See also

- [Lifecycle Management](../lifecycle-management/index.md)
- [Azure cost](../../cost/index.md)
