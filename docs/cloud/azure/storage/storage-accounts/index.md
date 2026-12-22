---
tags:
  - azure
  - storage
description: "Azure storage accounts: safe settings for a new account, LRS, ZRS and GRS compared, stop using account keys, SAS links, and failover."
---
# Azure Storage Accounts

<div class="kb-summary">
A storage account holds blobs, file shares, queues and tables. Its settings decide who gets in, from where, and how many copies there are.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "User or app\nwith a role"
k: "Somebody with\nthe account key"
fw: "Network rules"
sa: "Storage account"

u -> fw: "only what the\nrole allows"
k -> fw: "everything"
fw -> sa
```

## Create a safe account

```bash
az storage account create --resource-group <rg> --name <account> --location <region> \
  --kind StorageV2 --sku Standard_ZRS \
  --min-tls-version TLS1_2 --https-only true \
  --allow-blob-public-access false --allow-shared-key-access false
```

The name is unique in the world: 3 to 24 small letters and numbers. It can't be changed later. Then turn on [protection from deletion](../blob-storage/index.md#protect-from-deletion) and set the [network rules](../private-endpoints/index.md).

## How many copies?

| Type | Copies | Survives |
|---|---|---|
| LRS | 3 in one data center | A broken disk or rack |
| ZRS | 3 in different zones | Also the loss of a data center |
| GRS | LRS here and LRS in a second region | Also the loss of a region, but only after failover |
| GZRS | ZRS here and LRS in a second region | Both |
| RA-GRS, RA-GZRS | The same | You can also read the second region at any time |

- The copy in the second region is **always a bit behind**. After an unplanned failover, the newest data can be missing.
- The archive tier doesn't work with ZRS, GZRS and RA-GZRS.

How far is it behind?

```bash
az storage account show --resource-group <rg> --name <account> --expand geoReplicationStats \
  --query geoReplicationStats --output json
```

!!! danger "Failover isn't a test button"
    After an unplanned failover, everything written after `lastSyncTime` is **lost**, and the account has only LRS in the new region. Read [the guide for failover](https://learn.microsoft.com/azure/storage/common/storage-disaster-recovery-guidance) before you need it. For tests there's a planned failover, which doesn't lose data.

## Stop using account keys

A key opens the whole account and doesn't say who used it. Use Entra ID with roles.

1. Find out who still uses keys: **Metrics** → **Transactions** → split by **Authentication**. Look at a whole month.
2. For names and addresses, turn on resource logs for a while. The field is `AuthenticationType`.
3. Change the applications to a [managed identity](../../identity/managed-identities/index.md).
4. Turn off keys:

```bash
az storage account update --resource-group <rg> --name <account> --allow-shared-key-access false
```

5. If something stops working, set it back to `true`, and look for the application you missed.

This also blocks links (SAS) that were signed with the key, and mounting file shares with the key. Which accounts still allow keys?

```bash
az storage account list --query "[?allowSharedKeyAccess!=\`false\`].{name:name, group:resourceGroup}" --output table
```

An empty value also means "allowed". That's why the query asks for "not false".

**You can't turn them off yet?** Then rotate the keys: move all applications to `key2`, renew `key1`, and next time the other way round. Links that were signed with the old key stop working at once.

## Links for others (SAS)

| Kind | Signed with | Assessment |
|---|---|---|
| User delegation SAS | Your Entra ID sign-in | Use this. Valid for at most 7 days |
| Service SAS, account SAS | Account key | Avoid. To take one back, you often have to renew the key |

Give only `r`, for one file, for a few hours. How to do it: [Storage commands](../../cli-reference/storage/index.md).

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `AuthorizationPermissionMismatch` | Data role missing | Role "Storage Blob Data Reader" or "Contributor". Wait up to 10 minutes |
| `AuthorizationFailure` | Network rules | Check your address and the private endpoint |
| `KeyBasedAuthenticationNotPermitted` | Keys are turned off | Sign in with `--auth-mode login` |
| `StorageAccountAlreadyTaken` | Somebody in the world has this name | Choose another |
| Account was deleted | | It can often be restored within 14 days: **Storage accounts** → **Restore** |

Prevent the last one with a lock: `az lock create --lock-type CanNotDelete`. It protects the account, **not the files in it**.

## Sources

- [Security recommendations](https://learn.microsoft.com/azure/storage/blobs/security-recommendations)
- [Redundancy](https://learn.microsoft.com/azure/storage/common/storage-redundancy)
- [Prevent access with keys](https://learn.microsoft.com/azure/storage/common/shared-key-authorization-prevent)
- [Restore a deleted account](https://learn.microsoft.com/azure/storage/common/storage-account-recover)

## See also

- [Storage commands](../../cli-reference/storage/index.md)
- [Encryption](../encryption/index.md)
