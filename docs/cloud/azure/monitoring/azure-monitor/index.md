---
tags:
  - azure
  - monitoring
description: "Azure Monitor: metrics and logs compared, the agent and data collection rules for VMs, roll it out with policy, check that data arrives, and retired agents."
---
# Azure Monitor

<div class="kb-summary">
Azure Monitor is the name for everything that collects, stores and shows monitoring data in Azure. For VMs you need an agent as well.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM with agent"
dcr: "Data collection rule:\nwhat, how often, where to"
ws: "Log Analytics\nworkspace"
az: "Azure service"
ds: "Diagnostic setting"

vm -> dcr -> ws
az -> ds -> ws
```

## Metrics or logs?

| | [Metrics](../metrics/index.md) | [Logs](../log-analytics/index.md) |
|---|---|---|
| What | Numbers, every minute | Texts with many fields |
| Example | CPU 87 % | "Login failed for user sa" |
| Kept | 93 days | 30 days and longer, as you set it |
| Fast alerts | Yes, after one minute | After some minutes |
| Costs | Mostly none | For each GB |

Without doing anything, you get metrics of the VM from outside: CPU, network, disk operations. You **don't** see how full a disk is, which services run, or what's in the event log. For that you need the agent.

## The agent

There's only one now: **Azure Monitor Agent**. The *Log Analytics agent* (MMA, OMS) and the *diagnostics extension* (WAD, LAD) are retired. How to find and replace them: [VM Extensions](../../compute/extensions/index.md).

It needs three things:

1. A managed identity at the VM.
2. The extension itself.
3. A **data collection rule** (DCR) connected to the VM. **Without a rule it sends nothing**, and there's no error message.

```bash
az vm identity assign --resource-group <rg> --name <vm>
az vm extension set --resource-group <rg> --vm-name <vm> --name AzureMonitorLinuxAgent --publisher Microsoft.Azure.Monitor --enable-auto-upgrade true
az monitor data-collection rule association create --name dcr-linux --resource <vm-id> --rule-id <dcr-id>
```

Create the rule in the portal: **Monitor** → **Data Collection Rules**. Start with little:

| System | Collect |
|---|---|
| Windows | System and Application: critical, error, warning. Free disk space, memory |
| Linux | Syslog from `warning` up, `auth` from `info` up. Free disk space, memory |

"Everything" is expensive, and nobody reads it.

## For all servers

Azure Policy has ready-made packages (*initiatives*), named "Enable Azure Monitor for VMs with Azure Monitoring Agent (AMA)". They install the agent and connect the rule, also for new VMs. For those that already exist, start a **remediation task**.

## Does data arrive?

```kusto
Heartbeat
| summarize Last = max(TimeGenerated) by Computer, Category, Version
| extend MinutesAgo = datetime_diff('minute', now(), Last)
| order by MinutesAgo desc
```

Every server should be under 5. `Category` says which agent it is. If you still see `Direct Agent`, that's the old one.

No data?

1. Is a rule connected? `az monitor data-collection rule association list --resource <vm-id>`
2. Can the VM get out on port 443 to `*.ods.opinsights.azure.com` and `*.handler.control.monitor.azure.com`?
3. Does the VM have an identity?
4. Log on Linux: `/var/opt/microsoft/azuremonitoragent/log/`.

## Servers outside of Azure

First connect them with [Azure Arc](https://learn.microsoft.com/azure/azure-arc/servers/overview). Then the same agent and the same rules work.

## Sources

- [Overview](https://learn.microsoft.com/azure/azure-monitor/fundamentals/overview)
- [Agent](https://learn.microsoft.com/azure/azure-monitor/agents/azure-monitor-agent-overview)
- [Data collection rules](https://learn.microsoft.com/azure/azure-monitor/data-collection/data-collection-rule-overview)
- [Network for the agent](https://learn.microsoft.com/azure/azure-monitor/agents/azure-monitor-agent-network-configuration)

## See also

- [Log Analytics](../log-analytics/index.md)
- [Diagnostic Settings](../diagnostic-settings/index.md)
