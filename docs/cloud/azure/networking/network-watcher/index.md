---
tags:
  - azure
  - networking
description: "Azure Network Watcher: find the blocking rule or route step by step, turn on flow logs of the virtual network, capture packets, and watch connections."
---
# Network Watcher

<div class="kb-summary">
Network Watcher answers the question "Why can't A reach B?" and records which connections existed.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

q: "A can't\nreach B"
f: "1 Rules"
r: "2 Route"
c: "3 Whole way"
p: "4 Packets"

q -> f: "allowed?"
f -> r: "right way?"
r -> c: "answers?"
c -> p: "still unclear"
```

## Step by step

The VM must be running.

**1. Is a rule blocking?**

```bash
az network watcher test-ip-flow --resource-group <rg> --vm <vm> --direction Outbound --protocol TCP \
  --local 10.100.8.4:50000 --remote 10.100.9.4:1433
```

`Deny` comes with the name of the rule. See [Network Security Groups](../network-security-groups/index.md).

**2. Which way does it take?**

```bash
az network watcher show-next-hop --resource-group <rg> --vm <vm> --source-ip 10.100.8.4 --dest-ip 10.100.9.4
```

`None` means it's thrown away. See [Route Tables](../route-tables/index.md).

**3. Test the whole way.** This really opens a connection, and needs the extension "Network Watcher Agent" in the VM:

```bash
az vm extension set --resource-group <rg> --vm-name <vm> --publisher Microsoft.Azure.NetworkWatcher --name NetworkWatcherAgentLinux
az network watcher test-connectivity --resource-group <rg> --source-resource <vm> \
  --dest-address db.example.internal --dest-port 1433
```

`Unreachable` with a list of steps shows where it ends. For Windows, the extension is called `NetworkWatcherAgentWindows`.

**4. Do both tests say "allowed"?** Then the cause is usually in the server: its own firewall, a program that doesn't listen (`ss -tlnp`), or DNS that returns the wrong address (`nslookup`).

## Flow logs

They show who talked to whom, and what was blocked. You need them for searching mistakes and after an attack. **Turn them on before you need them.**

!!! warning "Not for network security groups any more"
    New flow logs for network security groups can't be created any more. Existing ones end on September 30, 2027. Use flow logs of the **virtual network**.

```bash
az network watcher flow-log create --location <region> --resource-group <rg> --name fl-<vnet> \
  --vnet <vnet> --storage-account <storage-id> --workspace <workspace-id> --traffic-analytics true --interval 10 --retention 90
az network watcher flow-log list --location <region> --output table
```

- The storage account must be in the same region.
- With `--traffic-analytics`, you can search with KQL. That costs per GB.
- Don't turn on both kinds for the same servers, or you pay twice.

What was blocked during the last day?

```kusto
NTANetAnalytics
| where SubType =~ "FlowLog" and TimeGenerated > ago(1d)
| where FlowStatus =~ "Denied"
| summarize Count = count() by SrcIp, DestIp, DestPort, AclRule
| top 50 by Count
```

## Capture packets

```bash
az network watcher packet-capture create --resource-group <rg> --vm <vm> --name capture1 \
  --storage-account <storage-id> --time-limit 300 \
  --filters '[{"protocol":"TCP","remoteIPAddress":"10.100.9.4","remotePort":"1433"}]'
az network watcher packet-capture stop --location <region> --name capture1
```

Open the file with Wireshark. It can contain **passwords and personal data**. Use a filter and a time limit, protect the storage account, and delete the file afterwards.

## Watch all the time

**Connection monitor** tests important ways every few minutes, for example from Azure to the office, and can send an alert. In the portal: **Network Watcher** → **Connection monitor**.

## Is it turned on?

Azure turns on Network Watcher by itself for every region in which you create a network. It's in the group `NetworkWatcherRG`. Don't delete that group: your flow logs would be gone.

## Sources

- [Overview](https://learn.microsoft.com/azure/network-watcher/network-watcher-overview)
- [Flow logs of virtual networks](https://learn.microsoft.com/azure/network-watcher/vnet-flow-logs-overview)
- [Change from the old flow logs](https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-migrate)
- [Table NTANetAnalytics](https://learn.microsoft.com/azure/azure-monitor/reference/tables/ntanetanalytics)

## See also

- [Network Security Groups](../network-security-groups/index.md)
- [Route Tables](../route-tables/index.md)
