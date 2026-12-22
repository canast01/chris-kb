---
tags:
  - architecture
  - azure
description: "Azure Integration reference covering Azure VM Deployment Flow, Azure AD Connect (Hybrid Identity), Azure Monitor → SIEM, GitHub Actions + OIDC Federation..."
---
# Azure Integration

<div class="kb-summary">
Azure Integration reference covering Azure VM Deployment Flow, Azure AD Connect (Hybrid Identity), Azure Monitor → SIEM, GitHub Actions + OIDC Federation, Terraform Remote State and 2 more sections.

*Applies to: Azure*
</div>

## Azure VM Deployment Flow

```d2
direction: right

request: "Deployment Request\nPortal / CLI / Terraform" {shape: rectangle}
rbacCheck: "RBAC Check\nMicrosoft.Compute/virtualMachines/write" {shape: rectangle}
policyCheck: "Azure Policy Evaluation\nallowed SKUs · allowed regions" {shape: rectangle}
resourceGroup: "Resource Group\nrg-prod-euw-app" {shape: rectangle}
vnetPlace: "VNet / Subnet Placement\nsnet-prod-euw-app" {shape: rectangle}
nsgApply: "NSG Applied\ndefault rules + custom" {shape: rectangle}
diskAttach: "Managed Disk\nOS + data disks attached" {shape: rectangle}
extensions: "Extensions Applied\nMonitor Agent · Defender · Custom Script" {shape: rectangle}
running: "VM Running\nProvisioning State: Succeeded" {shape: rectangle}

request -> rbacCheck
rbacCheck -> policyCheck
policyCheck -> resourceGroup
resourceGroup -> vnetPlace
vnetPlace -> nsgApply
nsgApply -> diskAttach
diskAttach -> extensions
extensions -> running
```

## Azure AD Connect (Hybrid Identity)

```powershell
# Check AD Connect sync status
Import-Module ADSync
Get-ADSyncScheduler           # Verify SyncCycleEnabled = True
Get-ADSyncConnectorRunStatus  # Last sync status
```

Verify sync health in Entra ID admin center: Identity → Hybrid management → Azure AD Connect.

If sync fails:
```powershell
Start-ADSyncSyncCycle -PolicyType Delta   # Force delta sync
Start-ADSyncSyncCycle -PolicyType Initial # Full sync (slow — only if required)
```

## Azure Monitor → SIEM

Configure diagnostic settings to send to Log Analytics and Event Hub:

```bash
# Enable diagnostic settings on a resource (example: NSG)
az monitor diagnostic-settings create --name "to-log-analytics" \
    --resource <nsg-resource-id> \
    --workspace <log-analytics-workspace-id> \
    --logs '[{"category": "NetworkSecurityGroupEvent", "enabled": true}]'

# Stream to Splunk/Elastic via Event Hub
az eventhubs eventhub create --name azure-logs --namespace-name <ns> -g <rg>
# Configure Splunk Add-on for Microsoft Cloud Services to pull from Event Hub
```

## GitHub Actions + OIDC Federation

No client secrets — use OIDC:

```bash
# Create federated credential on service principal
az ad app federated-credential create --id <app-id> --parameters '{
  "name": "github-actions-main",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:org/repo:ref:refs/heads/main",
  "audiences": ["api://AzureADTokenExchange"]
}'
```

```yaml
# .github/workflows/deploy.yml
- uses: azure/login@v2
  with:
    client-id: ${{ secrets.AZURE_CLIENT_ID }}
    tenant-id: ${{ secrets.AZURE_TENANT_ID }}
    subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
```

## Terraform Remote State

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-terraform-state"
    storage_account_name = "corpterraformstateprod"
    container_name       = "tfstate"
    key                  = "prod/vnet/terraform.tfstate"
  }
}
```

State storage account standards:
- Versioning enabled
- Soft delete enabled (30-day retention)
- Network access restricted to Terraform runner IPs

## Azure Backup

```bash
# List recovery vaults
az backup vault list --output table

# List protected items in vault
az backup item list --vault-name <vault> -g <rg> --output table

# Trigger ad-hoc backup
az backup protection backup-now --vault-name <vault> -g <rg> \
    --item-name <vm-name> --container-name <container> \
    --backup-management-type AzureIaasVM --retain-until 2026-12-31
```

## Key Vault Integration

```bash
# Verify Key Vault is accessible
az keyvault show --name <kv-name> --query 'properties.provisioningState'

# Grant access to a managed identity
az keyvault set-policy --name <kv-name> \
    --object-id <managed-identity-object-id> \
    --secret-permissions get list

# Test secret retrieval
az keyvault secret show --vault-name <kv-name> --name <secret-name>
```

---

## See also

- [Azure — Design Standards](../design-standards/)
