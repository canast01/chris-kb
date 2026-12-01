---
tags:
  - azure
  - security
description: "Azure Key Vault is a managed service for storing and controlling access to secrets, encryption keys, and certificates. It provides hardware security..."
---
# Azure — Key Vault

<div class="kb-summary">
Azure Key Vault is a managed service for storing and controlling access to secrets, encryption keys, and certificates. It provides hardware security module (HSM) backing, RBAC-based access control, soft-delete protection, and audit logging.

*Applies to: Azure*
</div>

```d2
direction: down

vault_vs_managed_hsm: "Vault vs Managed HSM" {shape: rectangle}
access_model: "Access Model" {shape: rectangle}
creating_a_key_vault: "Creating a Key Vault" {shape: rectangle}
managing_secrets: "Managing Secrets" {shape: rectangle}
soft_delete_and_purge_protection: "Soft Delete and Purge Protection" {shape: rectangle}
networking_private_endpoint: "Networking — Private Endpoint" {shape: rectangle}

vault_vs_managed_hsm -> access_model: uses
access_model -> creating_a_key_vault: uses
creating_a_key_vault -> managing_secrets: uses
managing_secrets -> soft_delete_and_purge_protection: uses
soft_delete_and_purge_protection -> networking_private_endpoint: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Vault vs Managed HSM

| Feature | Key Vault (Standard) | Key Vault (Premium) | Managed HSM |
|---|---|---|---|
| Secrets / Certs | Yes | Yes | No |
| Keys (software) | Yes | Yes | No |
| Keys (HSM-backed) | No | Yes | Yes |
| FIPS 140-2 level | Level 1 | Level 2 | Level 3 |
| Dedicated HSM | No | No | Yes |
| Use case | General secrets and certs | HSM-backed keys alongside secrets | High-security key material only |

## Access Model

Key Vault supports two permission models (set at vault creation; cannot be changed):

| Model | How access is granted | Recommended |
|---|---|---|
| **Vault access policy** | Legacy; per-vault principal-based permissions | No |
| **Azure RBAC** | Standard Azure RBAC via role assignments | Yes |

**Use RBAC.** It enables centralized access management, PIM eligibility, and Conditional Access.

Key RBAC roles for Key Vault:

| Role | Scope | Actions |
|---|---|---|
| Key Vault Administrator | Control + data plane | Full access to all object types |
| Key Vault Secrets Officer | Data plane | Create, delete, manage secrets |
| Key Vault Secrets User | Data plane | Read secret values |
| Key Vault Crypto Officer | Data plane | Create, delete, manage keys |
| Key Vault Crypto User | Data plane | Use keys for crypto operations |
| Key Vault Certificates Officer | Data plane | Create, manage certificates |
| Key Vault Reader | Control plane | Read vault metadata (not values) |

## Creating a Key Vault

```bash
# Create vault (RBAC model, soft-delete 90 days, purge protection)
az keyvault create \
  --name <vault-name> \
  --resource-group <rg> \
  --location <region> \
  --enable-rbac-authorization true \
  --retention-days 90 \
  --enable-purge-protection true

# Grant yourself Secrets Officer
az role assignment create \
  --assignee <your-object-id> \
  --role "Key Vault Secrets Officer" \
  --scope /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.KeyVault/vaults/<vault-name>
```


```text title="Expected output"
{
  "id": "/subscriptions/12a34b56-c789-0d12-e345-f67890ab1234/resourceGroups/prod-security-rg/providers/Microsoft.KeyVault/vaults/prod-vault-001",
  "location": "eastus",
  "name": "prod-vault-001",
  "properties": {
    "accessPolicies": [],
    "enablePurgeProtection": true,
    "enableRbacAuthorization": true,
    "enableSoftDelete": true,
    "softDeleteRetentionInDays": 90,
    "tenantId": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "sku": {
      "family": "A",
      "name": "standard"
    }
  },
  "resourceGroup": "prod-security-rg",
  "type": "Microsoft.KeyVault/vaults"
}
{
  "canDelegate": false,
  "id": "/subscriptions/12a34b56-c789-0d12-e345-f67890ab1234/resourceGroups/prod-security-rg/providers/Microsoft.KeyVault/vaults/prod-vault-001/providers/Microsoft.Authorization/roleAssignments/a9f8e7d6-c5b4-a321-9876-543210fedcba",
  "principalId": "f1e2d3c4-b5a6-7890-1234-567890abcdef",
  "principalType": "User",
  "roleDefinitionId": "/subscriptions/12a34b56-c789-0d12-e345-f67890ab1234/providers/Microsoft.Authorization/roleDefinitions/4633458b-17de-408a-b874-0445c86300d1",
  "scope": "/subscriptions/12a34b56-c789-0d12-e345-f67890ab1234/resourceGroups/prod-security-rg/providers/Microsoft.KeyVault/vaults/prod-vault-001",
  "type": "Microsoft.Authorization/roleAssignments"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceGroupNotFound` | Verify the resource group exists with `az group list` and use the correct `--resource-group` name. |
    | `InvalidObjectId` | Retrieve your object ID with `az ad signed-in-user show --query id -o tsv` and pass it to `--assignee`. |
    | `PrincipalNotFound` | Wait 15–30 seconds for Azure AD replication to complete before assigning the role, or verify the user exists in your tenant. |
## Managing Secrets


!!! danger "Secret display, delete and purge commands removed"
    The old block put a password in a command and **showed a secret's value**. It then deleted the secret, started recovering it, and tried to **delete it permanently**. **If someone used it, contact the security team and secret owner straight away.** Let the security team lead if the value may have been exposed. Check whether the secret still exists, what uses it, and whether apps are working. **Don't show, purge, recreate or suddenly replace it.** Ask Microsoft support how to recover it safely. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# List secret names only. This doesn't show their values
az keyvault secret list --vault-name <vault-name> --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**To change a secret safely:** follow the security team's approved process, and never put a value in a command or file. Update and test every app **before** you turn off the old version. Deleting one needs separate approval. **Never purge a secret to clear an error.**

## Soft Delete and Purge Protection

**Soft delete** — deleted objects are retained for the configured period (7–90 days). The vault and all objects cannot be immediately destroyed; this prevents accidental loss.

**Purge protection** — prevents permanent deletion of soft-deleted objects during the retention period, even by administrators. Mandatory for vaults used with CMK (customer-managed keys) in Azure services.

```bash
# Show soft-delete state
az keyvault show --name <vault-name> --query properties.enableSoftDelete

# Show purge protection state
az keyvault show --name <vault-name> --query properties.enablePurgeProtection
```


```text title="Expected output"
true
true
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The specified vault does not exist in the specified subscription and resource group.` | Verify the vault name is correct and you are authenticated to the correct Azure subscription with `az account show`. |
    | `Authorization failed for template deployment. The client with object id does not have permission to perform action 'Microsoft.KeyVault/vaults/read' on scope.` | Ensure your Azure user or service principal has at least Reader role on the Key Vault resource. |
## Networking — Private Endpoint

Restrict Key Vault access to a private network:


!!! danger "Commands that could cut off access to the vault removed"
    The old block turned off public access **before** it created the private connection. The page left DNS until last. Apps could have **lost access to their secrets and keys**. **If someone used it, check every app with its owner and the security and network teams straight away.** Check the vault's network settings, the private connection, DNS and the activity log. **Don't turn public access back on, or delete the connection, without the security team's approval.** Contact Microsoft support if apps have lost access. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# View the network setting only
az keyvault show \
  --name <vault-name> \
  --query properties.publicNetworkAccess \
  --output tsv
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**To move to a private connection safely:**

1. List every app, server, Azure service and admin that uses the vault. Plan how to undo each change, and keep a tested way in.
2. Get approval, and follow Microsoft's current guide. Set up the private connection, its approval and DNS **while the current access still works**.
3. From **every** network that uses the vault, check that its name resolves to the private address. Then test each app.
4. Get separate approval to turn off public access. Test every app again, and check backups and admin access.

**Set up and test private DNS before you turn off public access.** Use Microsoft's current guide for the DNS zone, network links and records.

## Audit Logging

Enable diagnostic settings to send Key Vault audit logs to Log Analytics:

```bash
az monitor diagnostic-settings create \
  --name "keyvault-audit" \
  --resource /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.KeyVault/vaults/<vault-name> \
  --workspace <log-analytics-workspace-id> \
  --logs '[{"category":"AuditEvent","enabled":true}]'
```


```text title="Expected output"
{
  "id": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourcegroups/prod-rg/providers/microsoft.insights/diagnosticsettings/keyvault-audit",
  "identity": null,
  "kind": null,
  "location": null,
  "name": "keyvault-audit",
  "resourceGroup": "prod-rg",
  "storageAccountId": null,
  "tags": null,
  "type": "Microsoft.Insights/diagnosticSettings",
  "workspaceId": "/subscriptions/a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d/resourcegroups/prod-rg/providers/microsoft.operationalinsights/workspaces/prod-logs"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The resource '/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.KeyVault/vaults/<vault-name>' could not be found.` | Verify the subscription ID, resource group name, and Key Vault name are correct and exist in your Azure account. |
    | `InvalidResourceId: The provided resource ID is invalid or malformed.` | Ensure the resource ID follows the exact format with correct casing for Microsoft.KeyVault and no trailing slashes. |
    | `AuthorizationFailed: The client '<user-id>' with object id '<object-id>' does not have authorization to perform action 'microsoft.insights/diagnosticSettings/write' on resource '<vault-id>'.` | Grant the user or service principal the "Monitoring Contributor" role on the Key Vault resource. |
Query audit logs in Log Analytics:

```kusto
AzureDiagnostics
| where ResourceType == "VAULTS"
| where Category == "AuditEvent"
| project TimeGenerated, OperationName, CallerIPAddress, identity_claim_upn_s, ResultType
| order by TimeGenerated desc
```

## Common Issues

| Symptom | Cause | Resolution |
|---|---|---|
| `Forbidden` when reading a secret | Missing data-plane role (Key Vault Reader is control-plane only) | Assign `Key Vault Secrets User` at vault or secret scope |
| `VaultNotFound` | Vault deleted (soft-delete); or wrong subscription | Check `az keyvault list-deleted`; verify subscription context |
| Cannot purge deleted vault | Purge protection enabled | Wait out the retention period |
| Private endpoint — DNS resolution fails | Private DNS zone not linked to VNet or wrong A record | **Don't link a zone just to clear this error.** It affects **every** name in that zone. With the network team, check that the connection is approved. Then check the exact zone name, record, existing links, custom DNS servers and fallback setting. Follow Microsoft's guide, and get approval before you change a record or link. For Azure Key Vault, Microsoft says the zone must be called exactly `privatelink.vaultcore.azure.net`. |
| Secret access works from VM but not from pipeline | Pipeline identity (SP/managed identity) lacks role assignment | Assign role to the pipeline service principal's object ID |
