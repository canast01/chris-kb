---
tags:
  - reference
  - vmware
  - vsan
description: "vSAN commands for health, objects, resync, disks and network, from the ESXi shell and PowerCLI."
---
# vSAN Cheat Sheet

<div class="kb-summary">
Commands to check vSAN health, objects, disks and network. Nearly all of them only read.

*Applies to: VMware vSAN 8.0, OSA and ESA*
</div>

## Is it healthy?

Run these on one host in the cluster.

| Command | What it shows |
|---|---|
| `esxcli vsan cluster get` | Is this host in the cluster, and how many members are there? |
| `esxcli vsan health cluster list` | All health tests and their colour |
| `esxcli vsan health cluster get -t "<test name>"` | Details of one test. `-t` is needed |
| `esxcli vsan debug object health summary get` | How many objects are healthy, reduced or inaccessible |
| `esxcli vsan debug resync summary get` | Data that still has to be copied |
| `esxcli vsan debug resync list` | The objects being copied |

!!! tip "Wait for the resync"
    Don't put the next host in maintenance mode until the resync summary shows nothing left to copy.

## Disks

| Command | What it shows |
|---|---|
| `esxcli vsan storage list` | Disks that vSAN uses (OSA) |
| `esxcli vsan storagepool list` | Disks in the storage pool (ESA) |
| `esxcli vsan debug disk list` | Health and use of each disk |

!!! danger "Removing a disk"
    `esxcli vsan storage remove` doesn't move data away unless you ask for it: the default is `noAction`. Use the vSphere Client, or follow the [disk steps](../../virtualization/vmware/products/vsan/operations/disks-and-hosts.md).

## Network

| Command | What it shows |
|---|---|
| `esxcli vsan network list` | VMkernel ports for vSAN |
| `esxcli vsan cluster unicastagent list` | The other hosts this host talks to |
| `vmkping -I vmk2 -d -s 8972 <other-host>` | Do large packets (MTU 9000) get through? |

## PowerCLI

```powershell
Test-VsanClusterHealth -Cluster cluster01
Get-VsanSpaceUsage -Cluster cluster01
Get-VsanResyncingComponent -Cluster cluster01
Get-VsanClusterConfiguration -Cluster cluster01
```

## See also

- [Command reference](../../virtualization/vmware/products/vsan/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/vsan/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/vsan/operations/health-checks.md)
