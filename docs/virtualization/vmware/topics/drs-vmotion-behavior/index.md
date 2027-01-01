---
tags:
  - vmware
description: "How vMotion moves a running VM, what it needs, which VMs can not move, how DRS decides, and what to check when a move fails."
---
# DRS and vMotion Behavior

<div class="kb-summary">
How a running VM moves to another host, and why it sometimes does not.

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "VM runs on host A"
b: "Memory is copied\nto host B"
c: "Changed memory\nis copied again"
d: "Very short stop,\nlast changes"
e: "VM runs on host B"
a -> b -> c -> d -> e
```

## What vMotion needs

| Need | Detail |
|---|---|
| Network | A vMotion adapter on both hosts, with at least 250 Mbps for each move. 10 GbE is better |
| Delay | 150 ms there and back at most |
| Processor | Same maker and similar functions. **EVC** makes different generations equal |
| Networks and storage | The target host has the same port groups and can reach the disks |

Shared storage is **not** needed: vMotion can copy the disks too. That takes longer. VMware Tools are not needed either.

## VMs that can't move

- A **CD drive of the host** is connected. Disconnect it.
- A USB device of the host is connected and **not enabled for vMotion**.
- A PCI card is passed through directly.
- A disk is on local storage and the target has no room for it.

A VM with a raw disk (RDM) **can** move, if the target host sees the same LUN.

## How DRS decides

| Mode | Start of a VM | Later moves |
|---|---|---|
| Manual | Asks you | Asks you |
| Partially automated | By itself | Asks you |
| **Fully automated** | By itself | By itself |

DRS checks every minute. The **migration threshold** has 5 steps: 1 only moves when it must, 5 moves often. **3 is the normal choice.** Hosts that aren't equally full are normal. DRS looks at whether the **VMs** get what they need.

## Look

```powershell
Get-Cluster | Select-Object Name, DrsEnabled, DrsAutomationLevel, EVCMode

# moves of the last day
Get-VIEvent -Start (Get-Date).AddDays(-1) -MaxSamples 5000 |
  Where-Object { $_.GetType().Name -match 'VmMigratedEvent' } |
  Select-Object CreatedTime, @{N='VM';E={$_.Vm.Name}}, @{N='From';E={$_.SourceHost.Name}}, @{N='To';E={$_.Host.Name}}

# VMs with a connected CD drive
Get-VM | Get-CDDrive | Where-Object { $_.ConnectionState.Connected } | Select-Object Parent, IsoPath, HostDevice
```

## A move fails

1. **Read the message.** The compatibility check names the reason.
2. **Stops at the start?** Test the vMotion network: `vmkping -I <vmk> <address of the other host>`. If vMotion has its own network stack, add `-S vmotion`.
3. **"CPU is incompatible"?** Use EVC. Running VMs may have to be switched off and on once.
4. **DRS doesn't move anything?** Look for rules and for a VM setting of its own. Rules: [Cluster failure domains](../cluster-failure-domains/index.md#keep-vms-apart).

Sources: [limits for VMs](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vcenter-and-host-management/migrating-virtual-machines/migration-with-vmotion/virtual-machine-conditions-and-limitation-for-vmotion.html), [network](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vcenter-and-host-management/migrating-virtual-machines/migration-with-vmotion/host-configuration-for-vmotion/vmotion-networking-requirements.html), [without shared storage](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vcenter-and-host-management/migrating-virtual-machines/migration-with-vmotion/migration-with-vmotion-in-environments-without-shared-storage/requirements-and-limitations-for-vmotion-without-shared-storage.html)

## See also

- [Packet loss](../network-packet-loss/index.md)
- [HA admission control](../ha-admission-control/index.md)
