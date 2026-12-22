---
tags:
  - azure
  - storage
description: "Azure storage encryption: Microsoft or customer-managed keys, set up your own key, rotate it safely, encryption at host, and what to do if the key is gone."
---
# Azure Storage Encryption

<div class="kb-summary">
Azure encrypts everything it stores, without a setting. Your decision is only who controls the key.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Your data"
k: "Data key"
r: "Main key"
kv: "Key Vault"

d -> k: "encrypted with"
k -> r: "protected by"
r -> kv: "yours, if you want"
```

## Which key?

| | Microsoft's key | Your own key in Key Vault |
|---|---|---|
| Work | None | Rotation, rights, monitoring |
| Protection | The same strength (AES-256) | The same strength |
| You can block all access | No | Yes |
| Risk | None | **Key gone, data gone** |

Take your own key only if a rule or contract asks for it.

## What encryption doesn't do

Whoever may read the file, gets it readable. Encryption helps if somebody steals a disk from the data center. Roles, network rules and backups protect from stolen accounts and ransomware.

## Set up your own key

1. Create a vault with **purge protection**. Without it, Azure doesn't accept the vault.
2. Create the key, with automatic rotation.
3. Give the storage account an identity, and the identity the role "Key Vault Crypto Service Encryption User".
4. Wait some minutes, then connect the key **without a version**. Azure then takes new versions by itself.

```bash
az storage account update --resource-group <rg> --name <account> --assign-identity
PRINCIPAL=$(az storage account show --resource-group <rg> --name <account> --query identity.principalId --output tsv)

az role assignment create --assignee-object-id "$PRINCIPAL" --assignee-principal-type ServicePrincipal \
  --role "Key Vault Crypto Service Encryption User" --scope <key-vault-resource-id>

az storage account update --resource-group <rg> --name <account> \
  --encryption-key-source Microsoft.Keyvault \
  --encryption-key-vault https://<vault>.vault.azure.net --encryption-key-name <key>

az storage account show --resource-group <rg> --name <account> --query encryption
```

There's no interruption, and the data isn't written again: only the data key gets a new protection.

## Rotate

Azure looks for a new version **once a day**. After a rotation, wait at least 24 hours before you turn off the old version. Never delete old versions: backups and snapshots can still need them.

## Disks

| Method | Encrypts | Remark |
|---|---|---|
| Standard | Data in storage | Always on |
| Disk encryption set | The same, with your key | For many disks at once |
| **Encryption at host** | Also temporary disk and cache | Recommended addition |
| Azure Disk Encryption (BitLocker, dm-crypt) | Inside the VM | Ends on September 15, 2028 |

!!! danger "Azure Disk Encryption: move before September 15, 2028"
    After that date, disks with Azure Disk Encryption **can't be unlocked after a restart**. The change to encryption at host needs new disks and a new VM, so [plan it early](https://learn.microsoft.com/azure/virtual-machines/disk-encryption-migrate).

Encryption at host must be allowed once for the subscription, and the VM must be stopped to turn it on:

```bash
az feature register --namespace Microsoft.Compute --name EncryptionAtHost
az vm deallocate --resource-group <rg> --name <vm>
az vm update --resource-group <rg> --name <vm> --set securityProfile.encryptionAtHost=true
az vm start --resource-group <rg> --name <vm>
```

## On the way

```bash
# Accounts that still allow old TLS versions or HTTP
az storage account list --query "[?minimumTlsVersion!='TLS1_2' && minimumTlsVersion!='TLS1_3' || enableHttpsTrafficOnly!=\`true\`].{name:name, tls:minimumTlsVersion, httpsOnly:enableHttpsTrafficOnly}" --output table
```

NFS shares and SMB shares have their own settings for encryption in transit. See [Azure Files](../azure-files/index.md).

## Everything returns 403 since the key was changed

1. Is the key turned on and not expired? Look in the vault.
2. Was it deleted? With soft delete you can recover it: `az keyvault key recover --vault-name <vault> --name <key>`.
3. Does the identity of the account still have its role?
4. Does the firewall of the vault allow trusted Microsoft services?

As soon as the key is reachable, access returns after some time. **If the key is finally gone, nobody can read the data, not even Microsoft.**

## Sources

- [Encryption of data at rest](https://learn.microsoft.com/azure/storage/common/storage-service-encryption)
- [Customer-managed keys](https://learn.microsoft.com/azure/storage/common/customer-managed-keys-overview)
- [Encryption for disks](https://learn.microsoft.com/azure/virtual-machines/disk-encryption-overview)

## See also

- [Key Vault](../../security/key-vault/index.md)
- [Storage Accounts](../storage-accounts/index.md)
