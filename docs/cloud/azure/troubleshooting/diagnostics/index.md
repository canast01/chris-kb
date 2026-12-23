---
tags:
  - azure
  - troubleshooting
description: "Azure diagnostics step by step: context, change, health, network path, inside the VM, logs and metrics, with commands and how to read the result."
---
# Azure — Diagnostics

<div class="kb-summary">
How to find the cause with commands and logs, from outside to inside.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

c: "1. Context"
a: "2. Change"
h: "3. Health"
n: "4. Network"
i: "5. Inside the VM"
l: "6. Logs"

c -> a -> h -> n -> i -> l
```

## Before you begin

- Note the exact error, time (**UTC**), and who is affected.
- Role *Reader* is enough for most. *Run command* needs *Virtual Machine Contributor*.
- `az network watcher` needs Network Watcher in the region. It's usually on by itself.

## 1. Context

```bash
az account show --query "{name:name, id:id}" --output table
az group show --name <rg> --query location --output tsv
```

`ResourceGroupNotFound` nearly always means: wrong subscription.

## 2. What was changed?

```bash
az monitor activity-log list --resource-group <rg> --offset 24h \
  --query "[?category.value=='Administrative'].{time:eventTimestamp, who:caller, what:operationName.localizedValue, state:status.value}" --output table
```

For changes to single fields, **Change Analysis** in the portal shows old and new values.

## 3. Health

```bash
az vm get-instance-view --resource-group <rg> --name <vm> \
  --query "{state:instanceView.statuses[].displayStatus, agent:instanceView.vmAgent.statuses[0].displayStatus}" --output json
az vm extension list --resource-group <rg> --vm-name <vm> --query "[].{name:name, state:provisioningState}" --output table
```

Agent not `Ready`: then *Run command*, backup and extensions don't work. It's often a blocked `168.63.129.16`.

## 4. Network

| Question | Command |
|---|---|
| Which rule applies? | `az network watcher test-ip-flow` |
| Where does the packet go? | `az network watcher show-next-hop` |
| Does the connection work? | `az network watcher test-connectivity` |
| What's really on the wire? | `az network watcher packet-capture create` |

```bash
az network watcher show-next-hop --resource-group <rg> --vm <vm> --source-ip <vm-address> --dest-ip <destination>
az network watcher test-connectivity --resource-group <rg> --source-resource <vm> --dest-address <name-or-address> --dest-port 443
```

Next hop `None`: there's no route, so the packet is thrown away. Details: [Network Watcher](../../networking/network-watcher/index.md).

## 5. Inside the VM

```bash
# Linux
az vm run-command invoke --resource-group <rg> --name <vm> --command-id RunShellScript \
  --scripts "uptime; free -m; df -h; ss -tlnp; journalctl -p err -n 50 --no-pager"

# Windows
az vm run-command invoke --resource-group <rg> --name <vm> --command-id RunPowerShellScript \
  --scripts "Get-Volume; Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2} -MaxEvents 20 | Format-List TimeCreated, Message"
```

It runs as `root` or `SYSTEM`, shows only the last 4,096 bytes, and leaves an entry in the activity log.

**If the system doesn't respond:** boot log and picture of the screen, then the **serial console** in the portal.

```bash
az vm boot-diagnostics get-boot-log --resource-group <rg> --name <vm>
```

## 6. Logs and metrics

```bash
az monitor metrics list --resource <resource-id> --metric "Percentage CPU" --interval PT5M --offset 6h --aggregation Maximum --output table
```

In Log Analytics:

```kusto
Heartbeat
| summarize Last = max(TimeGenerated) by Computer
| where Last < ago(10m)
```

More queries: [Log Analytics](../../monitoring/log-analytics/index.md).

**Slow, but nothing is at 100 %?** Look at the limits of the VM size and disk: metrics *VM Uncached IOPS Consumed Percentage* and *Data Disk IOPS Consumed Percentage*. At 100, Azure slows it down, although the system itself shows nothing.

## Save for later

[azure-collect.sh](../../operations/scripts/index.md#2-collect-facts-for-an-incident) saves the most important things in one folder. Do it **before** you restart or repair anything.

## Verify resolution

- You can explain **why** it failed, not only what helped.
- The same test as at the start now shows a good result.
- Packet captures are removed. They contain customer data.

## Sources

- [Run command](https://learn.microsoft.com/azure/virtual-machines/run-command-overview)
- [Serial console](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/serial-console-overview)
- [Network Watcher](https://learn.microsoft.com/azure/network-watcher/network-watcher-overview)
- [Disk metrics](https://learn.microsoft.com/azure/virtual-machines/disks-metrics)

## See also

- [Azure — Common Issues](../common-issues/index.md)
- [Azure — Escalation](../escalation/index.md)
