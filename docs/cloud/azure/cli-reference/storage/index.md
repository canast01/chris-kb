---
tags:
  - azure
  - cli
  - storage
description: "Azure CLI commands for storage: secure accounts, upload and download with your sign-in, temporary links, versions, and restoring a deleted blob."
---
# Storage Accounts & Blobs

<div class="kb-summary">
Work with storage accounts and files in them. Managing an account and reading its data are two different rights.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

y: "You"
a: "Storage account\n(settings)"
c: "Container"
b: "Blob"

y -> a: "Contributor"
y -> b: "Storage Blob Data\nReader or Contributor"
a -> c -> b
```

## Look

```bash
az storage account list --query "[].{name:name, group:resourceGroup, sku:sku.name, publicBlobs:allowBlobPublicAccess, keys:allowSharedKeyAccess, tls:minimumTlsVersion}" --output table

# Can deleted data be restored?
az storage account blob-service-properties show --account-name <account> \
  --query "{blobs:deleteRetentionPolicy, containers:containerDeleteRetentionPolicy, versions:isVersioningEnabled}"
```

## Files

Always use `--auth-mode login`. Without it, `az` takes the account key, which opens **everything** in the account. Owners and Contributors may fetch this key. So as long as keys are allowed, a Contributor can read all data, even without a data role.

```bash
az storage container list --account-name <account> --auth-mode login --output table
az storage blob list --account-name <account> --container-name <container> --auth-mode login \
  --query "[].{name:name, bytes:properties.contentLength, changed:properties.lastModified}" --output table

az storage blob upload --account-name <account> --container-name <container> \
  --name reports/2026-12.pdf --file ./2026-12.pdf --auth-mode login
az storage blob download --account-name <account> --container-name <container> \
  --name reports/2026-12.pdf --file ./2026-12.pdf --auth-mode login
```

`upload` doesn't replace an existing blob unless you add `--overwrite`. For many or large files, use `azcopy copy`. Avoid `azcopy sync --delete-destination=true` unless you've tested it with `--dry-run`.

| Problem | Cause | Solution |
|---|---|---|
| `You do not have the required permissions` | You have only a management role | Role "Storage Blob Data Reader" or "Contributor" |
| `AuthorizationFailure`, 403 | Firewall of the account | Use the private endpoint, or ask for access |
| `KeyBasedAuthenticationNotPermitted` | Account keys are turned off. That's good | `--auth-mode login` |

## Create an account

```bash
az storage account create --resource-group <rg> --name <account> --location westeurope \
  --sku Standard_ZRS --kind StorageV2 --min-tls-version TLS1_2 \
  --allow-blob-public-access false --allow-shared-key-access false

az storage account blob-service-properties update --resource-group <rg> --account-name <account> \
  --enable-delete-retention true --delete-retention-days 30 \
  --enable-container-delete-retention true --container-delete-retention-days 30 \
  --enable-versioning true
```

Before you turn off keys on an **existing** account, look for applications that still use them. They'd stop at once.

Old versions cost money. Delete them after some time with a [lifecycle rule](../../storage/lifecycle-management/index.md).

## A temporary link

For a person without an account in your directory:

```bash
az storage blob generate-sas --account-name <account> --container-name <container> \
  --name reports/2026-12.pdf --permissions r --expiry 2026-12-23T18:00Z --https-only \
  --auth-mode login --as-user --full-uri
```

- `--as-user` signs it with your sign-in, not with the key. It works for at most 7 days.
- Give only `r` (read), for one file, for a short time.
- **Everybody who has the link can use it.** Don't put it into tickets or chats that many people read.
- If it gets into the wrong hands, tell the security team. They can revoke it: `az storage account revoke-delegation-keys -g <rg> -n <account>`. It can take a while to work, and it stops **all** links of this kind for the account.

## Restore a deleted blob

```bash
az storage blob list --account-name <account> --container-name <container> --include d --auth-mode login \
  --query "[?deleted].{name:name, deleted:properties.deletedTime}" --output table
az storage blob undelete --account-name <account> --container-name <container> --name <blob> --auth-mode login
```

This works only while soft delete keeps the data. With versioning, the last content is a version. Copy that version over the name in the portal.

A deleted **account** can sometimes be restored within 14 days. Don't create a new one with the same name. Open the page "Storage accounts" → "Restore" in the portal straight away.

## Sources

- [Access data with the Azure CLI](https://learn.microsoft.com/azure/storage/blobs/authorize-data-operations-cli)
- [Create a user delegation SAS](https://learn.microsoft.com/azure/storage/blobs/storage-blob-user-delegation-sas-create-cli)
- [Soft delete for blobs](https://learn.microsoft.com/azure/storage/blobs/soft-delete-blob-overview)
- [Recover a deleted storage account](https://learn.microsoft.com/azure/storage/common/storage-account-recover)

## See also

- [Azure Storage](../../storage/index.md)
- [Private endpoints](../../storage/private-endpoints/index.md)
