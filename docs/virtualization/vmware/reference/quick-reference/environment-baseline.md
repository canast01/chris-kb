---
tags:
  - reference
  - vmware
description: "A form to record what your VMware environment looks like when it is healthy, with a script for the numbers."
---
# Environment Baseline

<div class="kb-summary">
Write down what your environment looks like on a good day. In an outage, you then know what changed.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

a: "Collect\nthe numbers"
b: "Store it outside\nVMware"
c: "Compare when\nsomething breaks"

a -> b -> c
c -> a: after each change
```

## Collect the numbers

This only reads:

```powershell
# vCenter version
$global:DefaultVIServers | Select-Object Name, Version, Build

# Hosts by cluster and build
Get-VMHost | Group-Object { $_.Parent.Name }, Version, Build |
  Select-Object Count, Name

# How much there is
[pscustomobject]@{
  Clusters   = @(Get-Cluster).Count
  Hosts      = @(Get-VMHost).Count
  VMs        = @(Get-VM).Count
  Datastores = @(Get-Datastore).Count
}
```

## Fill in the rest

| Area | Write down |
|---|---|
| **Versions** | vCenter, ESXi, NSX, vSAN, firmware |
| **Networks** | VLAN, IP range and MTU for management, vMotion, vSAN, storage and NSX tunnels |
| **Services** | DNS, time, sign-in, log and backup servers |
| **Storage** | Type, size, use, number of paths, storage policies |
| **Normal load** | CPU, memory and disk delay at the busiest hour |
| **Backup** | Tool, times, how long it takes, last tested restore |
| **Access** | Who has admin rights, and where the emergency passwords are kept. **Not the passwords** |
| **Contacts** | Teams, vendors, contract numbers |

## Keep it useful

- Update it after every change, and check it every three months
- Keep a copy **outside the virtual environment**. You need it when that is down
- Limit who can read it. It helps an attacker too

## See also

- [Healthy state](healthy-state-reference.md)
- [Capacity planning](../../topics/scenarios/capacity-planning.md)
