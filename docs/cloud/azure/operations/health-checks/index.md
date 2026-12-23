---
tags:
  - azure
  - operations
description: "Azure health check routine with commands: Service Health, resource health, alerts, backup, VPN, quotas and unused resources, with what a good result looks like."
---
# Azure — Health Checks

<div class="kb-summary">
A round of ten minutes that shows whether something is broken, unprotected or about to run out.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Microsoft:\nis Azure all right?"
b: "Yours:\nis it running?"
c: "Backup:\ndid it work?"
d: "Soon:\nwhat runs out?"

a -> b -> c -> d
```

## Before you begin

- Role **Reader** is enough for all commands here. They change nothing.
- Set the subscription first. Most wrong results come from looking in the wrong one.
- `az graph` needs the extension once: `az extension add --name resource-graph`.

## Run This Routine

```bash
# 0. Where am I?
az account set --subscription <subscription>
az account show --query "{name:name, id:id}" --output table

# 1. VMs that aren't running
az vm list --show-details --query "[?powerState!='VM running'].{vm:name, group:resourceGroup, state:powerState}" --output table

# 2. Resources Azure itself calls sick
az graph query --output table --query "data[]" -q "
healthresources
| where type =~ 'microsoft.resourcehealth/availabilitystatuses'
| where properties.availabilityState in ('Unavailable', 'Degraded')
| project id = tostring(properties.targetResourceId), state = tostring(properties.availabilityState)"

# 3. Failed backups of the last 24 hours, for each vault
az backup job list --vault-name <vault> --resource-group <rg> --status Failed --output table

# 4. VPN connections
az network vpn-connection show --name <connection> --resource-group <rg> --query connectionStatus --output tsv

# 5. How much of the quota is used?
az vm list-usage --location westeurope --query "[?currentValue!='0'].{name:localName, used:currentValue, limit:limit}" --output table
```

| Step | Good | Otherwise |
|---|---|---|
| 1 | Only VMs that are off on purpose | `VM stopped` still costs money; `VM deallocated` doesn't, except for the disks |
| 2 | Empty | [Service Health](../../monitoring/service-health/index.md) |
| 3 | Empty | [Azure Backup](../../backup-dr/azure-backup/index.md) |
| 4 | `Connected` | [VPN Gateway](../../networking/vpn-gateway/index.md) |
| 5 | Below 80 % | Request more **before** you need it |

As a script with an exit code: [azure-daily.sh](../scripts/index.md#1-daily-check).

## Weekly

```bash
# Recommendations with high impact
az advisor recommendation list --query "[?impact=='High'].{area:category, problem:shortDescription.problem}" --output table

# Disks that belong to no VM. Ask the owner before anything is removed
az disk list --query "[?diskState=='Unattached'].{disk:name, group:resourceGroup, GB:diskSizeGB}" --output table

# Public addresses. Do you know each one?
az network public-ip list --query "[].{name:name, group:resourceGroup, address:ipAddress}" --output table
```

Also look at [Cost Management](../../cost/cost-management/index.md) and at secrets that end soon: [azure-expiry.sh](../scripts/index.md#4-what-ends-soon).

## What this doesn't show

- Whether the **application** works. For that you need a test from outside: [Alerts](../../monitoring/alerts/index.md).
- Whether a backup can be **restored**. Only a test shows that: [Restore Testing](../../backup-dr/restore-testing/index.md).

## Verify

Stop a test VM and run step 1. If it isn't in the list, you're looking at the wrong subscription.

## Sources

- [Resource Health](https://learn.microsoft.com/azure/service-health/resource-health-overview)
- [States of a VM](https://learn.microsoft.com/azure/virtual-machines/states-billing)
- [Quotas](https://learn.microsoft.com/azure/quotas/quotas-overview)

## See also

- [Azure — Scripts](../scripts/index.md)
- [Azure — Diagnostics](../../troubleshooting/diagnostics/index.md)
