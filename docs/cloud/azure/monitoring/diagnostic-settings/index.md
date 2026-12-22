---
tags:
  - azure
  - monitoring
description: "Azure diagnostic settings: turn on resource logs, choose where to send them, which logs matter for which service, do it with policy, and find resources without one."
---
# Diagnostic Settings

<div class="kb-summary">
Most Azure services write detailed logs only if you ask for them. A diagnostic setting says which logs, and where they go.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Key Vault,\nfirewall, database..."
d: "Diagnostic setting"
w: "Log Analytics:\nsearch, alerts"
s: "Storage account:\ncheap archive"
e: "Event Hubs:\nother systems"

r -> d
d -> w
d -> s
d -> e
```

!!! warning "What isn't recorded can't be found later"
    Without a diagnostic setting, nobody can say after an attack who read a secret. Turn it on **before** something happens.

## Where to?

| Target | For | Note |
|---|---|---|
| Log Analytics | Searching and alerts | Normal choice |
| Storage account | Keeping for years | Must be in the same region. Delete old files with a [lifecycle rule](../../storage/lifecycle-management/index.md) |
| Event Hubs | Splunk and other systems | Same region |

One resource can have up to five settings.

## Turn it on

```bash
az monitor diagnostic-settings categories list --resource <resource-id> --query "value[].{name:name, kind:categoryType}" --output table

az monitor diagnostic-settings create --name to-workspace --resource <resource-id> --workspace <workspace-id> \
  --logs '[{"categoryGroup":"audit","enabled":true}]' --export-to-resource-specific true
```

- **Groups:** `audit` contains who did what. `allLogs` contains everything, and can become expensive. Not every service knows both.
- With `--export-to-resource-specific true`, each kind of log gets its own table with clear columns. Without it, everything goes into the large table `AzureDiagnostics`. Some services don't know this option.
- For storage accounts, the setting belongs to the part: add `/blobServices/default` to the ID.

## What's worth it?

| Service | Logs | Why |
|---|---|---|
| Key Vault | `AuditEvent` | Who read which secret |
| Azure Firewall | Network and application rules, threat intelligence | What was blocked |
| Application Gateway | Access, WAF | Errors and attacks |
| Storage with important data | Read, write, delete | Who took which file |
| SQL Database | Auditing, separate setting at the server | Who asked for what |
| Kubernetes | `kube-audit-admin`, `guard` | Changes in the cluster. `kube-audit` is very large |
| VPN gateway | Tunnel, IKE | Why the tunnel fell |
| Recovery Services vault | Reporting data | Backup reports |

Network security groups: use [flow logs](../../networking/network-watcher/index.md) for traffic.

## For all resources

By hand, you'll always forget one. Azure Policy has ready packages, named "Enable audit category group resource logging for supported resources to Log Analytics". Start a remediation task for those that already exist.

Which key vaults have none?

```bash
for id in $(az keyvault list --query "[].id" --output tsv); do
  n=$(az monitor diagnostic-settings list --resource "$id" --query "length(@)" --output tsv)
  [ "$n" = "0" ] && echo "no logs: $id"
done
```

## Does it work?

The first data can take up to 90 minutes. Then for example for Key Vault:

```kusto
AZKVAuditLogs
| where TimeGenerated > ago(1h)
| summarize count() by OperationName, Identity = tostring(Identity)
```

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Table is empty | Nothing has happened, or too early | Do something, wait 90 minutes |
| "Category group isn't supported" | Service doesn't know it | Take single categories from the list |
| Data in `AzureDiagnostics` and not in the new table | Old setting | Change to resource specific. Old data stays where it is |
| Resource was created again, logs are missing | Setting is gone with it | Policy |
| Bill grows | `allLogs` with a busy service | Only `audit`, or fewer categories |

## Sources

- [Diagnostic settings](https://learn.microsoft.com/azure/azure-monitor/platform/diagnostic-settings)
- [Logs of all services](https://learn.microsoft.com/azure/azure-monitor/platform/resource-logs-categories)
- [With policy](https://learn.microsoft.com/azure/azure-monitor/platform/diagnostic-settings-policy)

## See also

- [Log Analytics](../log-analytics/index.md)
- [Activity Log](../activity-log/index.md)
