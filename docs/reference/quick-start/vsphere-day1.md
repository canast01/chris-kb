---
tags:
  - reference
  - quick-start
  - vmware
description: "Your first hour in a vSphere environment: what to look at, read-only PowerCLI commands, and questions to ask."
---
# vSphere Day 1

<div class="kb-summary">
Your first hour in a vSphere environment that you don't know. You only look, and change nothing.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. Look around"
b: "2. Is it healthy?"
c: "3. Save a list"
d: "4. Ask questions"
e: "Now you may\nplan changes"
a -> b -> c -> d -> e
```

## Before you begin

- Ask for a **read-only** account. It's enough for this whole page
- Find out who to call when something is red

## 1. Look around

| What | Where in the vSphere Client |
|---|---|
| Clusters and hosts | *Hosts and Clusters* |
| VMs | *VMs and Templates* |
| Datastores | *Storage* |
| Switches and port groups | *Networking* |
| Version of vCenter | Click the vCenter, then *Summary* |

## 2. Is it healthy?

| Look at | Where | Good |
|---|---|---|
| Alarms | vCenter → *Monitor* → *Triggered Alarms* | None that nobody can explain |
| Hosts | Cluster → *Hosts* | All *Connected*, none in maintenance mode without a reason |
| Datastores | *Storage*, sorted by free space | Under 75% used |
| vSAN | Cluster → *Monitor* → *vSAN* → health page | Green |
| HA and DRS | Cluster → *Configure* | On, with admission control |
| Appliance | `https://<vcenter>:5480` | Health is good, and the **last backup worked** |

**Something is red?** Tell the owner. Don't try to fix it on your first day.

## 3. Save a list

These commands only read:

```powershell
Connect-VIServer -Server <vcenter>

Get-VMHost | Select-Object Name, Parent, Version, Build, ConnectionState,
  @{N='MemUsedPct';E={[math]::Round(100*$_.MemoryUsageGB/$_.MemoryTotalGB)}} |
  Sort-Object Name | Format-Table -AutoSize

Get-Datastore | Select-Object Name, Type,
  @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB)}},
  @{N='UsedPct';E={[math]::Round(100*(1-$_.FreeSpaceGB/$_.CapacityGB))}} |
  Sort-Object UsedPct -Descending | Format-Table -AutoSize

Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeGB |
  Sort-Object Created | Format-Table -AutoSize

Get-VM | Select-Object Name, PowerState, NumCpu, MemoryGB, VMHost |
  Export-Csv ./vms.csv -NoTypeInformation

Disconnect-VIServer -Confirm:$false
```

**Old snapshots are a common surprise.** They grow, slow down the VM and fill the datastore. Tell the owner, and don't delete them yourself.

More scripts are in the [inventory pages](../../virtualization/vmware/reference/inventory/index.md).

## 4. Ask

- [ ] Which VMs are the most important ones? Who owns them?
- [ ] When was the last **restore test**?
- [ ] When is the next update, and until when is this version supported?
- [ ] How do changes work here? Who approves them?
- [ ] What happens if this building is lost?
- [ ] Where are the passwords for an emergency?
- [ ] What do people here never touch, and why?

## Verify

You can say how many clusters, hosts and VMs there are, what's red, and who to call. Your list is saved in a safe place, because it helps attackers too.

## See also

- [Monitoring Thresholds](../monitoring-thresholds/index.md)
- [vCenter Cheat Sheet](../cheat-sheets/vcenter.md)
- [NSX Day 1](nsx-day1.md)
