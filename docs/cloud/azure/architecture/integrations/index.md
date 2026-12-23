---
tags:
  - azure
  - architecture
description: "Azure integrations: hybrid identity and the 2027 deadline for Entra Connect, GitHub Actions without secrets, Terraform state, logs to a SIEM, and servers outside Azure."
---
# Azure Integration

<div class="kb-summary">
How to connect Azure with your own Active Directory, your network, GitHub, Terraform and your SIEM, without passwords where possible.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

ad: "Your own AD"
net: "Your own network"
gh: "GitHub"
tf: "Terraform"
az: "Azure"
siem: "SIEM"

ad -> az: "Entra Connect"
net -> az: "VPN, ExpressRoute"
gh -> az: "OIDC"
tf -> az: "state in storage"
az -> siem: "Event Hubs"
```

## Active Directory

!!! warning "Deadline: April 7, 2027"
    *Microsoft Entra Connect Sync* must have version **2.6.84.0 or later** and sign in with an application by then. After that date, older servers stop synchronizing.

On the server with Entra Connect:

```powershell
Import-Module ADSync
(Get-ADSyncGlobalSettings).Parameters | Where-Object Name -eq 'Microsoft.Synchronize.ServerConfigurationVersion' | Select-Object Value
Get-ADSyncScheduler | Select-Object SyncCycleEnabled, StagingModeEnabled, NextSyncCycleStartTimeInUTC
Start-ADSyncSyncCycle -PolicyType Delta
```

- As standard it runs every 30 minutes. `Delta` starts it at once.
- Every version ends 12 months after a newer one appears. So put an update in the calendar each year.
- For new or simple environments, **Entra Cloud Sync** is easier: only small agents on two servers, and Microsoft updates them.
- Protect the server like a domain controller.

## Network

[VPN Gateway](../../networking/vpn-gateway/index.md) for the start, [ExpressRoute](../../networking/expressroute/index.md) if you need steady speed. For names in both directions: [Azure DNS](../../networking/azure-dns/index.md).

## GitHub Actions without a password

1. Create an app and connect it with the repository: [Authentication](../../security/authentication/index.md#programs).
2. Give it a role only at the resource group it changes.
3. In the workflow:

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      - run: az deployment group what-if --resource-group rg-shop-prod --template-file main.bicep
```

If the job has an `environment`, the `subject` must be `repo:<organization>/<repository>:environment:production`. If it doesn't fit exactly, you get `AADSTS700213` or `AADSTS70021`.

## Terraform state

The state file contains passwords in plain text. So keep it in a storage account that only the pipeline can read:

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstateprod01"
    container_name       = "tfstate"
    key                  = "network/prod.tfstate"
    use_azuread_auth     = true
    use_oidc             = true
  }
}
```

- `use_azuread_auth`: sign-in with a role (*Storage Blob Data Contributor*), without the key of the account.
- Turn on versions and soft delete for the container. That's your backup.
- Azure locks the file while Terraform runs. If a run was aborted: `terraform force-unlock <id>`, but only if nobody else is working.

## Logs to a SIEM

- **Microsoft Sentinel:** works directly on the Log Analytics workspace.
- **Splunk, Elastic and others:** [diagnostic settings](../../monitoring/diagnostic-settings/index.md) → Event Hubs → the SIEM fetches it. Give it a consumer group of its own, otherwise two programs take data from each other.

At least send: activity log, sign-in and audit logs of Entra ID, Key Vault, firewall, and alerts of Defender for Cloud.

## Servers outside of Azure

**Azure Arc** shows servers in your data center or at AWS as resources in Azure. Then policies, updates, monitoring and Defender work for them too. The agent needs only outgoing HTTPS. Whoever has rights to the Arc resource can run scripts on the server, so give few people access.

## Sources

- [Versions of Entra Connect](https://learn.microsoft.com/entra/identity/hybrid/connect/reference-connect-version-history)
- [Cloud Sync](https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/what-is-cloud-sync)
- [GitHub Actions](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Terraform state](https://learn.microsoft.com/azure/developer/terraform/store-state-in-azure-storage)
- [Azure Arc](https://learn.microsoft.com/azure/azure-arc/servers/overview)

## See also

- [Microsoft Entra ID](../../identity/entra-id/index.md)
- [Azure — How It Works](../how-it-works/index.md)
