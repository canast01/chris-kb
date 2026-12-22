---
tags:
  - azure
  - monitoring
description: "Azure Service Health: is it Azure or us, set up the alert that everyone needs, planned maintenance, Resource Health of one resource, and retirements."
---
# Service Health

<div class="kb-summary">
Service Health tells you about problems and planned work at Microsoft that affect your resources. Look here first if several things break at once.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

s: "Azure status:\nthe whole world"
h: "Service Health:\nyour subscriptions"
r: "Resource Health:\none resource"
a: "Alert to your team"

s -> h: "more exact"
h -> r: "more exact"
h -> a
r -> a
```

## Is it Azure or us?

1. **Service Health** in the portal: is there an active problem for your region?
2. The resource → **Help** → **Resource health**: does Azure say `Unavailable` or `Degraded`?
3. You can't open the portal at all? [azure.status.microsoft](https://azure.status.microsoft/) shows large problems.
4. Everything is green? Then it's probably you. What was changed last? [Activity Log](../activity-log/index.md).

At the beginning of a problem, everything can still be green. Your own monitoring is often faster.

## The alert that everyone needs

It costs nothing. Without it, important mails from Microsoft reach only the owner of the subscription.

```bash
az monitor activity-log alert create --resource-group <rg> --name service-health --scope /subscriptions/<subscription-id> \
  --condition category=ServiceHealth --action-group <action-group-id>
```

- You need it for **each** subscription.
- The action group must have the region **Global**.
- Use a group address that people read.

## Four kinds of messages

| Kind | Example | What to do |
|---|---|---|
| Service issues | Storage in West Europe is slow | Inform your users, decide on a [failover](../../backup-dr/failover/index.md) |
| Planned maintenance | VMs restart on Tuesday | Choose your own time, if possible |
| Health advisories | A service ends in one year | Plan the change now |
| Security advisories | A gap affects your resources | Read it today |

The **health advisories** are the ones most often missed. Go through them once a month, and make a ticket with a date for each. All retirements in one list: **Advisor** → **Workbooks** → **Service Retirement**.

## All messages with a query

In **Resource Graph Explorer**:

```kusto
servicehealthresources
| where type == "microsoft.resourcehealth/events"
| extend kind = tostring(properties.EventType), state = tostring(properties.Status), title = tostring(properties.Title)
| where state == "Active"
| project kind, title, tracking = name, subscriptionId
```

## Resource Health

| State | Meaning |
|---|---|
| Available | Azure sees no problem. Your application can still be broken |
| Unavailable | Not reachable. The reason tells whether Azure or one of you did it |
| Degraded | Works, but slower |
| Unknown | No information for more than 10 minutes |

An alert if a VM fails because of Azure: **Service Health** → **Resource health** → **Add resource health alert**. Choose the reason *Platform initiated*, otherwise you get a message each time somebody stops a VM.

## Planned maintenance of VMs

Most maintenance isn't noticed: the VM stops for some seconds. If a restart is needed, you get a message before, and often a period in which **you** choose the time:

```bash
az vm get-instance-view --resource-group <rg> --name <vm> --query "instanceView.maintenanceRedeployStatus"
az vm perform-maintenance --resource-group <rg> --name <vm>
```

The second command restarts the VM **at once** on another host. The temporary disk is empty afterwards.

## After a problem

For large problems, Microsoft publishes a report about the cause: **Service Health** → **Health history**. Save it as PDF if you need it for customers. Money back for a broken promise doesn't come by itself: open a support request of the type *Billing*.

## Sources

- [Service Health](https://learn.microsoft.com/azure/service-health/overview)
- [Alerts](https://learn.microsoft.com/azure/service-health/alerts-activity-log-service-notifications-portal)
- [Resource Health](https://learn.microsoft.com/azure/service-health/resource-health-overview)
- [Maintenance of VMs](https://learn.microsoft.com/azure/virtual-machines/maintenance-notifications)

## See also

- [Azure Alerts](../alerts/index.md)
- [Azure Backup and DR](../../backup-dr/index.md)
