---
tags:
  - azure
  - storage
description: "Azure Blob Storage: hot, cool, cold and archive compared, protect blobs from deletion, copy a lot of data with AzCopy, and bring files back from archive."
---
# Azure Blob Storage

<div class="kb-summary">
Blob storage keeps files of any kind and size, and you reach them over HTTPS. It's cheap and nearly unlimited, but it isn't a drive.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

h: "Hot"
co: "Cool\n(30 days)"
cd: "Cold\n(90 days)"
a: "Archive\n(180 days)"

h -> co -> cd -> a: "cheaper to keep,\nmore expensive to read"
a -> h: "takes hours"
```

## Tiers

| Tier | For | Minimum time | Read |
|---|---|---|---|
| Hot | Used often | None | At once |
| Cool | Once a month or less | 30 days | At once |
| Cold | A few times a year | 90 days | At once |
| Archive | Hopefully never | 180 days | Only after hours |

- If you delete or move a file before the minimum time, you pay for the remaining days.
- Reading from cool, cold and archive costs extra. A wrong tier is often **more** expensive than hot.
- Many small files are expensive to move, because each file counts as one operation.
- [Lifecycle Management](../lifecycle-management/index.md) moves files automatically.

## Protect from deletion

```bash
az storage account blob-service-properties update --resource-group <rg> --account-name <account> \
  --enable-delete-retention true --delete-retention-days 14 \
  --enable-container-delete-retention true --container-delete-retention-days 14 \
  --enable-versioning true
```

| Protection | Helps if | Attention |
|---|---|---|
| Soft delete for blobs | A file was deleted | At least 7 days |
| Soft delete for containers | A whole container was deleted | |
| Versions | A file was overwritten | Old versions cost money. Delete them with a lifecycle rule. Not for accounts with hierarchical namespace |
| Lock on the account | Somebody deletes the account | Doesn't protect the files |
| Immutable storage (WORM) | An attacker or administrator wants to delete | A locked rule can't be shortened. Test with an unlocked one |
| Azure Backup with vault | All of this isn't enough, ransomware | A copy outside the account |

## Restore

```bash
# Deleted files. "deleted" shows which ones
az storage blob list --auth-mode login --account-name <account> --container-name <container> \
  --include d --query "[?deleted].{name:name, when:properties.deletedTime}" --output table

az storage blob undelete --auth-mode login --account-name <account> --container-name <container> --name <file>
```

**With versions turned on**, a deleted file is simply an old version. `undelete` doesn't bring it back as the current file. In the portal: turn on **Show deleted blobs** → the file → **Versions** → **Make current version**.

## Copy a lot of data

```bash
azcopy login
azcopy copy "/data/export" "https://<account>.blob.core.windows.net/<container>/" --recursive --dry-run
azcopy copy "/data/export" "https://<account>.blob.core.windows.net/<container>/" --recursive --put-md5
azcopy jobs list
azcopy jobs resume <job-id>
```

- `--dry-run` only shows what would happen.
- `--put-md5` stores a checksum. AzCopy compares it when you download the file.
- `azcopy sync` with `--delete-destination=true` **deletes** files at the destination. Always try it with `--dry-run` first.
- Limit the speed during the day: `--cap-mbps 200`.

## Bring back from archive

```bash
az storage blob set-tier --auth-mode login --account-name <account> --container-name <container> \
  --name <file> --tier Hot --rehydrate-priority Standard

az storage blob show --auth-mode login --account-name <account> --container-name <container> --name <file> \
  --query "{tier:properties.blobTier, status:properties.rehydrationStatus}"
```

"Standard" takes up to 15 hours. "High" can finish in less than an hour for files under 10 GB and costs more. If you want to keep the original in the archive, copy it to a new file in the hot tier.

A lifecycle rule can send the file back to the archive right away. See [Lifecycle Management](../lifecycle-management/index.md#typical-mistakes).

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `409 BlobArchived` | File is in the archive | Bring it back first |
| `403` | Role or network | [Storage Accounts](../storage-accounts/index.md#common-problems) |
| `503 ServerBusy` | Too many requests at the same time | Fewer at once, wait longer between attempts, spread the names |
| `409 PublicAccessNotPermitted` | Public access is turned off for the account | That's how it should be. Use a SAS link |
| Bill grows although nothing new arrives | Old versions, soft-deleted files | [Capacity](../capacity/index.md) |

## Sources

- [Access tiers](https://learn.microsoft.com/azure/storage/blobs/access-tiers-overview)
- [Data protection](https://learn.microsoft.com/azure/storage/blobs/data-protection-overview)
- [Bring blobs back from the archive](https://learn.microsoft.com/azure/storage/blobs/archive-rehydrate-overview)
- [AzCopy](https://learn.microsoft.com/azure/storage/common/storage-use-azcopy-v10)

## See also

- [Storage commands](../../cli-reference/storage/index.md)
- [Lifecycle Management](../lifecycle-management/index.md)
