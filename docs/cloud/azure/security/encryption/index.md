---
tags:
  - azure
  - security
description: "Azure encryption: what's encrypted without you, when an own key makes sense, set it up for storage and disks, encryption at host, and the end of Azure Disk Encryption."
---
# Azure — Encryption

<div class="kb-summary">
Azure already encrypts all stored data. This page shows what's left for you: own keys, the host of a VM, and the way over the network.

*Applies to: Azure CLI 2.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Where is\nthe data?"
r: "Stored:\nalways encrypted"
t: "On the way:\nTLS"
h: "In the VM host:\nturn it on"
k: "Whose key?"
m: "Microsoft's key\n(standard)"
c: "Your key"
q -> r -> k
q -> t
q -> h
k -> m
k -> c
```

## Before you begin

- For your own keys: a [Key Vault](../key-vault/index.md) with **purge protection** and roles, in the same region as the disks.
- Rights to give roles, because the service needs access to the key.
- Decide who watches over the key. If it's gone, the data is gone.

## What's encrypted already?

| Service | Without doing anything |
|---|---|
| Storage, managed disks, snapshots | Yes, AES-256, can't be turned off |
| Azure SQL Database | Yes (TDE), for new databases |
| Backup, Key Vault, Cosmos DB | Yes |
| Temporary disk and cache of a VM | Only with newer VM sizes (from version 5) or with *encryption at host* |
| SQL Server in a VM | Only the disk. Turn on TDE yourself |

## Do you need your own key?

| Reason | Own key? |
|---|---|
| "Data must be encrypted" | No, it already is |
| Law or contract demands control over the key | Yes |
| You want to be able to stop all access at once | Yes |
| Protection from stolen accounts | **No.** Whoever may read the data also gets it decrypted |

Own keys bring work: rotation, access, and a new reason for outages.

## Storage account

```bash
az storage account update --resource-group <rg> --name <account> --assign-identity
ID=$(az storage account show --resource-group <rg> --name <account> --query identity.principalId --output tsv)

az role assignment create --assignee-object-id "$ID" --assignee-principal-type ServicePrincipal \
  --role "Key Vault Crypto Service Encryption User" --scope <vault-id>

az storage account update --resource-group <rg> --name <account> \
  --encryption-key-source Microsoft.Keyvault --encryption-key-vault https://<vault>.vault.azure.net --encryption-key-name cmk-storage
```

Without a key version, storage looks for a new one once a day. The change works at once and without a break.

## Managed disks

Between key and disk there's a *disk encryption set*:

```bash
az disk-encryption-set create --resource-group <rg> --name des-prod --location <region> \
  --key-url https://<vault>.vault.azure.net/keys/cmk-disks --enable-auto-key-rotation true
```

Give its identity the same role as above. Then for each disk, **while the VM is deallocated**:

```bash
az disk update --resource-group <rg> --name <disk> --encryption-type EncryptionAtRestWithCustomerKey --disk-encryption-set des-prod
```

## Encryption at host

It also encrypts the temporary disk, the cache and the way from the host to the storage. It costs nothing and doesn't use the CPU of the VM.

```bash
az feature register --namespace Microsoft.Compute --name EncryptionAtHost
az feature show --namespace Microsoft.Compute --name EncryptionAtHost --query properties.state
az provider register --namespace Microsoft.Compute

az vm deallocate --resource-group <rg> --name <vm>
az vm update --resource-group <rg> --name <vm> --set securityProfile.encryptionAtHost=true
az vm start --resource-group <rg> --name <vm>
```

!!! warning "Azure Disk Encryption ends on September 15, 2028"
    ADE (BitLocker or dm-crypt inside the VM) is being retired. After that date, encrypted disks won't unlock after a restart. Use *encryption at host* for new VMs, and plan the change for old ones.

Who still uses ADE?

```kusto
resources
| where type == "microsoft.compute/virtualmachines/extensions"
| where properties.publisher == "Microsoft.Azure.Security" and properties.type startswith "AzureDiskEncryption"
| project vm = split(id, "/")[8], resourceGroup, subscriptionId
```

A VM that once had ADE can't use encryption at host, not even after decryption. You need a new VM with new disks. Plan enough time.

## On the way

- Demand TLS 1.2 or higher: [TLS Validation](../tls-validation/index.md).
- Traffic between Azure data centers is encrypted by Microsoft. Between two VMs in one network, it isn't visible to others, but not encrypted either. If a rule demands it: *virtual network encryption*, or TLS in the application.
- ExpressRoute **isn't** encrypted. If needed, use MACsec or a VPN over it.

## Check

```bash
az disk list --query "[].{disk:name, group:resourceGroup, type:encryption.type}" --output table
az vm list --query "[].{vm:name, atHost:securityProfile.encryptionAtHost}" --output table
```

`EncryptionAtRestWithPlatformKey` means the key of Microsoft.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| VM stopped and doesn't start | Key is disabled, expired or deleted | Enable the key, or bring it back |
| Disk can't be changed | VM is running | Deallocate |
| `EncryptionAtHost` isn't valid | Feature isn't registered, size can't do it | Register; other size |
| Copy to another region fails | The set and key are only in the first one | Vault and set in the target region too |

## Sources

- [Encryption at rest](https://learn.microsoft.com/azure/security/fundamentals/encryption-atrest)
- [Managed disks](https://learn.microsoft.com/azure/virtual-machines/disk-encryption)
- [Change from ADE](https://learn.microsoft.com/azure/virtual-machines/disk-encryption-migrate)
- [Storage with your own key](https://learn.microsoft.com/azure/storage/common/customer-managed-keys-overview)

## See also

- [Keys](../keys/index.md)
- [Azure Storage Encryption](../../storage/encryption/index.md)
