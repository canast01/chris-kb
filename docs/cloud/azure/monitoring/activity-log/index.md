---
tags:
  - azure
  - monitoring
description: "Azure activity log: find out who deleted something, keep it longer than 90 days, searches for risky changes, and alerts for the most important ones."
---
# Activity Log

<div class="kb-summary">
The activity log says who created, changed or deleted something in Azure. It doesn't say who read a file.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "Person or program"
arm: "Azure\n(create, change, delete)"
al: "Activity log\n(90 days)"
ws: "Workspace\n(as long as you want)"

u -> arm -> al
al -> ws: "diagnostic setting"
```

## What's in it, and what isn't

| Question | Log |
|---|---|
| Who deleted the VM? Who gave this right? | **Activity log** |
| Who signed in? | Sign-in logs of Entra ID |
| Who changed a user or a group? | Audit logs of Entra ID |
| Who read this file or this secret? | Resource log of the service: [Diagnostic Settings](../diagnostic-settings/index.md) |
| What happened inside the VM? | Agent |

You can't change or delete the activity log.

## Who was it?

```bash
az monitor activity-log list --resource-group <rg> --offset 7d --status Succeeded \
  --query "[?contains(operationName.value, 'delete')].{time:eventTimestamp, who:caller, what:operationName.localizedValue, on:resourceId}" --output table
```

- `caller` with an `@` is a person. A long number is a program or a managed identity. To find it: `az ad sp show --id <number> --query displayName`.
- Some deletions come from a policy or from Azure itself.
- Is the whole group gone? Then search without `--resource-group`, but with a short time.

In the portal: **Monitor** → **Activity log**. When you open an entry, **Change history** often shows the values before and after.

## Keep it longer

After 90 days it's gone. Attackers are often found later. So send it to a workspace, for **every** subscription:

```bash
az monitor diagnostic-settings subscription create --name to-workspace --location <region> --workspace <workspace-id> \
  --logs '[{"category":"Administrative","enabled":true},{"category":"Security","enabled":true},{"category":"ServiceHealth","enabled":true},{"category":"Alert","enabled":true},{"category":"Policy","enabled":true},{"category":"ResourceHealth","enabled":true}]'
```

In the workspace, the table is called `AzureActivity`. Receiving it costs nothing, and the first 90 days neither.

## Useful searches

Who gave somebody rights?

```kusto
AzureActivity
| where TimeGenerated > ago(30d)
| where OperationNameValue =~ "Microsoft.Authorization/roleAssignments/write" and ActivityStatusValue == "Success"
| project TimeGenerated, Caller, CallerIpAddress, _ResourceId
```

What was deleted?

```kusto
AzureActivity
| where TimeGenerated > ago(7d)
| where OperationNameValue endswith "/delete" and ActivityStatusValue == "Success"
| project TimeGenerated, Caller, OperationNameValue, _ResourceId
| order by TimeGenerated desc
```

Who opened something in a security group or firewall?

```kusto
AzureActivity
| where OperationNameValue has_any ("networkSecurityGroups/securityRules/write", "azureFirewalls/write", "firewallPolicies/ruleCollectionGroups/write")
| where ActivityStatusValue == "Success"
| project TimeGenerated, Caller, CallerIpAddress, _ResourceId
```

## Alerts that are worth it

These alerts cost nothing. Make them for each subscription:

| Operation | Why |
|---|---|
| `Microsoft.Authorization/roleAssignments/write` | Somebody got rights |
| `Microsoft.Authorization/locks/delete` | Somebody removes a protection |
| `Microsoft.Network/networkSecurityGroups/securityRules/write` | A port may be open |
| `Microsoft.KeyVault/vaults/delete` | Secrets are gone |
| `Microsoft.Insights/diagnosticSettings/delete` | Somebody turns off logs |

```bash
az monitor activity-log alert create --resource-group <rg> --name role-was-given --scope /subscriptions/<subscription-id> \
  --condition category=Administrative and operationName=Microsoft.Authorization/roleAssignments/write \
  --action-group <action-group-id>
```

## Sources

- [Activity log](https://learn.microsoft.com/azure/azure-monitor/platform/activity-log)
- [Fields and categories](https://learn.microsoft.com/azure/azure-monitor/platform/activity-log-schema)
- [Table AzureActivity](https://learn.microsoft.com/azure/azure-monitor/reference/tables/azureactivity)

## See also

- [Alerts](../alerts/index.md)
- [Azure RBAC](../../identity/rbac/index.md)
