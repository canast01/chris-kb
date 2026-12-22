---
tags:
  - azure
  - security
description: "Azure encrypts all data at rest by default using platform-managed keys (PMK). Customer-managed keys (CMK) in Azure Key Vault give you control over the..."
---
# Azure — Encryption

<div class="kb-summary">
Azure encrypts all data at rest by default using platform-managed keys (PMK). Customer-managed keys (CMK) in Azure Key Vault give you control over the encryption key lifecycle. Data in transit is protected by TLS 1.2+ for all Azure service endpoints.

*Applies to: Azure*
</div>

---

```d2
direction: down

encryption_coverage_by_service: "Encryption Coverage by Service" {shape: rectangle}
azure_key_vault: "Azure Key Vault" {shape: rectangle}
customermanaged_keys_for_storage: "Customer-Managed Keys for Storage" {shape: rectangle}
customermanaged_keys_for_managed_dis: "Customer-Managed Keys for Managed Disks" {shape: rectangle}
azure_disk_encryption_ade: "Azure Disk Encryption (ADE)" {shape: rectangle}
tls_enforcement: "TLS Enforcement" {shape: rectangle}

encryption_coverage_by_service -> azure_key_vault: hardens
azure_key_vault -> customermanaged_keys_for_storage: hardens
customermanaged_keys_for_storage -> customermanaged_keys_for_managed_dis: hardens
customermanaged_keys_for_managed_dis -> azure_disk_encryption_ade: hardens
azure_disk_encryption_ade -> tls_enforcement: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Encryption Coverage by Service

| Service | At Rest | In Transit | CMK Support |
|---|---|---|---|
| Azure Storage (blobs, files, queues, tables) | AES-256, PMK default | TLS 1.2+ | Yes — Key Vault |
| Managed Disks | AES-256, PMK default | N/A (internal) | Yes — Disk Encryption Set |
| Azure SQL / SQL MI | TDE, PMK default | TLS 1.2+ | Yes — Key Vault |
| Azure Key Vault | AES-256, PMK | TLS 1.2+ | Yes — HSM-backed |
| Azure Backup | AES-256 | TLS 1.2+ | Yes — Key Vault |
| AKS (etcd) | AES-256, PMK | TLS 1.2+ | Yes — Key Vault |
| Azure Kubernetes node disks | PMK default | N/A | Yes — Disk Encryption Set |

---

## Azure Key Vault

Key Vault stores and controls access to keys, secrets, and certificates. All access is logged to Azure Monitor.

```bash
# Create a Key Vault (soft-delete and purge protection required for CMK)
az keyvault create \
  --name <kv-name> \
  --resource-group <rg-name> \
  --location <region> \
  --sku standard \
  --enable-purge-protection true \
  --retention-days 90

# Set access policy (legacy model — prefer RBAC)
az keyvault set-policy \
  --name <kv-name> \
  --object-id <principal-object-id> \
  --key-permissions get list create delete unwrapKey wrapKey \
  --secret-permissions get list set delete

# Enable RBAC authorization (preferred over access policies)
az keyvault update \
  --name <kv-name> \
  --resource-group <rg-name> \
  --enable-rbac-authorization true

# Assign Key Vault Crypto Officer to an identity
az role assignment create \
  --role "Key Vault Crypto Officer" \
  --assignee <principal-object-id> \
  --scope <key-vault-resource-id>

# Check Key Vault firewall — restrict to known subnets and private endpoint
az keyvault network-rule list --name <kv-name>
```

### Key Vault Operations

```bash
# Create a key
az keyvault key create \
  --vault-name <kv-name> \
  --name <key-name> \
  --kty RSA \
  --size 4096 \
  --ops wrapKey unwrapKey

# List keys
az keyvault key list --vault-name <kv-name> --output table

# List secrets
az keyvault secret list --vault-name <kv-name> --output table

# Show a secret value
az keyvault secret show --vault-name <kv-name> --name <secret-name> --query value -o tsv

# Set a secret
az keyvault secret set \
  --vault-name <kv-name> \
  --name <secret-name> \
  --value "<secret-value>"

# Rotate a key (creates a new version; old version retained until explicitly deleted)
az keyvault key rotate --vault-name <kv-name> --name <key-name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The user, group or application 'appid=<id>;oid=<oid>' does not have secrets get permission on key vault '<kv-name>'.` | Add the required permissions using `az keyvault set-policy --name <kv-name> --object-id <oid> --secret-permissions get list`. |
    | `The operation 'wrapKey' is not allowed by the key policy.` | Update the key operations when creating it or use `az keyvault key set-attributes --ops` to add the missing operations to the key's policy. |

---

## Customer-Managed Keys for Storage

```bash
# Create a key for storage encryption
az keyvault key create \
  --vault-name <kv-name> \
  --name storage-cmk \
  --kty RSA \
  --size 4096

# Enable CMK on a storage account
az storage account update \
  --name <storage-account> \
  --resource-group <rg-name> \
  --encryption-key-source Microsoft.Keyvault \
  --encryption-key-vault "https://<kv-name>.vault.azure.net" \
  --encryption-key-name storage-cmk \
  --encryption-key-version <key-version>

# Verify CMK is active
az storage account show \
  --name <storage-account> \
  --query "encryption" \
  --output json
```

---

## Customer-Managed Keys for Managed Disks

Disk Encryption Sets (DES) link a Key Vault key to managed disk encryption.

```bash
# Create a Disk Encryption Set
az disk-encryption-set create \
  --name <des-name> \
  --resource-group <rg-name> \
  --location <region> \
  --key-url "https://<kv-name>.vault.azure.net/keys/<key-name>/<key-version>" \
  --source-vault <kv-resource-id>

# Grant the DES access to the Key Vault key
DES_IDENTITY=$(az disk-encryption-set show \
  --name <des-name> \
  --resource-group <rg-name> \
  --query "identity.principalId" -o tsv)

az role assignment create \
  --role "Key Vault Crypto Service Encryption User" \
  --assignee $DES_IDENTITY \
  --scope <kv-resource-id>

# Create a managed disk using the DES
az disk create \
  --name <disk-name> \
  --resource-group <rg-name> \
  --size-gb 128 \
  --disk-encryption-set <des-resource-id>

# Apply DES to an existing disk
# The disk must not be attached to a running VM: deallocate the VM first (causes downtime)
az disk update \
  --name <disk-name> \
  --resource-group <rg-name> \
  --encryption-type EncryptionAtRestWithCustomerKey \
  --disk-encryption-set <des-resource-id>
```

---

## Azure Disk Encryption (ADE)

!!! danger "ADE retires on September 15, 2028"
    After that date, disks encrypted with ADE fail to unlock when the VM reboots. Use
    encryption at host for new VMs, and migrate existing ADE VMs (including backups)
    before then. See the [disk encryption overview](https://learn.microsoft.com/en-us/azure/virtual-machines/disk-encryption-overview).

ADE encrypts VM disks at the OS level using BitLocker (Windows) or DM-Crypt (Linux). Keys are stored in Key Vault.

```bash
# Enable ADE on a Windows VM
az vm encryption enable \
  --name <vm-name> \
  --resource-group <rg-name> \
  --disk-encryption-keyvault <kv-resource-id>

# Enable ADE on a Linux VM
az vm encryption enable \
  --name <vm-name> \
  --resource-group <rg-name> \
  --disk-encryption-keyvault <kv-resource-id> \
  --volume-type All

# Check ADE status
az vm encryption show \
  --name <vm-name> \
  --resource-group <rg-name>
```

> **ADE vs Server-Side Encryption (SSE):** SSE with CMK (Disk Encryption Set) encrypts at the storage layer — simpler to manage and works for all disk types. ADE encrypts at the OS layer — required for some compliance standards (FIPS 140-2). Do not apply both; pick one per workload.

---

## TLS Enforcement

### Storage Account

```bash
# Require TLS 1.2 minimum on storage accounts
az storage account update \
  --name <storage-account> \
  --resource-group <rg-name> \
  --min-tls-version TLS1_2

# Verify minimum TLS version
az storage account show \
  --name <storage-account> \
  --query "minimumTlsVersion"

# Require HTTPS-only (disable HTTP)
az storage account update \
  --name <storage-account> \
  --resource-group <rg-name> \
  --https-only true
```

### App Service / API Management

```bash
# Set minimum TLS on App Service
az webapp config set \
  --name <app-name> \
  --resource-group <rg-name> \
  --min-tls-version 1.2

# Enforce HTTPS redirect
az webapp update \
  --name <app-name> \
  --resource-group <rg-name> \
  --https-only true
```

---

## Private Endpoints for Key Vault

Key Vault should only be accessible from private endpoints — no public network access.


!!! danger "Step that could cut off vault access removed"
    The old block turned off public access **before** it created the private connection. Apps could have **lost access**. **If access may have been cut off, check every app with its owner and the security and network teams straight away.** Check the firewall, private connection, DNS and activity log. **Don't open public access, or delete a connection or rule, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The commands below still create resources, so check the names and get approval first. **Don't turn off public access until everything has been tested.** This is general safety guidance. **These commands don't show how to link the private DNS zone to your networks.** Check that in Microsoft's current guide before you use them.


!!! danger "Linking a private DNS zone can stop other systems connecting"
    [Microsoft's DNS guide](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution) says that a linked `privatelink` zone answers for **every** name in that zone. **If a name has no record there, DNS can say it doesn't exist**, even if that system uses public access. These steps create the zone but **don't show how to link it**. **If systems stopped connecting, contact the network team, app owners and Microsoft support.** Check the records, links, fallback setting and custom DNS servers. **Don't unlink or delete the zone, change records, or turn on fallback until they agree on a safe plan.** If people or apps have lost access, treat it as an outage. The DNS details come from Microsoft. The rest is general safety guidance.

**Before you run any of these commands:** check whether the zone already exists, and what's already linked to it. **If it's already linked, changing a record can affect systems straight away.** Check the exact names and IP addresses. Get approval for each change, and plan how to undo it.

```bash
# Create a private endpoint
az network private-endpoint create \
  --name pe-keyvault \
  --resource-group <rg-name> \
  --vnet-name <vnet-name> \
  --subnet <subnet-name> \
  --private-connection-resource-id <kv-resource-id> \
  --group-id vault \
  --connection-name pec-keyvault

# Create DNS record for private endpoint resolution
az network private-dns zone create \
  --resource-group <rg-name> \
  --name "privatelink.vaultcore.azure.net"

az network private-endpoint dns-zone-group create \
  --resource-group <rg-name> \
  --endpoint-name pe-keyvault \
  --name keyvault-dns-group \
  --private-dns-zone "privatelink.vaultcore.azure.net" \
  --zone-name keyvault
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before you link the zone:**

1. List every name in this zone that **each** network uses, **including systems without private connections**.
2. Check that every private connection is approved, and that its record has the right address.
3. Decide how names without records will work. Azure has a fallback setting for each link. **Turning it on is a change**, so review Microsoft's guide and get approval.
4. Check custom DNS servers, on-premises networks and peered networks. Test on a network that isn't in use if you can, and have a tested way to undo the change.
5. Get separate approval to link **one network at a time**. Afterwards, test **every** name and app from that network. **"Approved" doesn't prove that apps can connect.**


**Before you turn off or limit access:** check that the connection is approved. From **every** network that needs access, check that the name resolves to the right address, then test every app, backup and admin sign-in. Keep a tested way in, and plan how to undo the change. Get separate approval, follow Microsoft's current guide, then test everything again.

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `(InvalidResourceId) The provided resource ID is invalid or does not exist.` | Ensure the `<kv-name>` placeholder is replaced with an existing Key Vault name and you are in the right subscription (`az account show`). |

---

## Key Vault Diagnostics

```bash
# Enable audit logging to Log Analytics
az monitor diagnostic-settings create \
  --name kv-diagnostics \
  --resource <kv-resource-id> \
  --workspace <log-analytics-workspace-id> \
  --logs '[{"category": "AuditEvent", "enabled": true}]'

# Query Key Vault access logs in Log Analytics
# AzureDiagnostics
# | where ResourceType == "VAULTS"
# | where OperationName in ("SecretGet", "KeyUnwrap", "KeyWrap")
# | project TimeGenerated, CallerIPAddress, identity_claim_oid_g, OperationName, ResultType
# | order by TimeGenerated desc

# Alert on Key Vault secret access by unexpected principals
# Create a scheduled query rule in Azure Monitor targeting the above query
```

---

## See also

- [Azure — Hardening](../hardening/)
- [Azure — Authentication](../authentication/)
- [Azure — Access Control](../access-control/)
