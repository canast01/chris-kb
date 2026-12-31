---
tags:
  - vmware
description: "What fails together: hosts, racks, power and switches. How many hosts each vSAN policy needs, how to set fault domains, and how to keep VMs apart."
---
# Cluster Failure Domains

<div class="kb-summary">
Which parts fail together, and how to spread your VMs and data over them.

*Applies to: vSphere and vSAN 7, 8 and 9*
</div>

## What fails together?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Site"
r: "Rack: power\nand switches"
h: "Host"
d: "Disk or card"
s -> r -> h -> d
```

| This fails | You lose | What helps |
|---|---|---|
| Disk or card | Part of the storage of one host | vSAN policy that allows one failure |
| Host | Its VMs, for some minutes | HA, and room on the other hosts |
| Switch | Paths of all hosts on it | Two network ports on **two switches** |
| Rack or power line | All hosts in it | Hosts in several racks, vSAN fault domains |
| Site | Everything there | Stretched cluster or replication |

## How many hosts does vSAN need?

| Policy | Failures | At least | Better | Raw space for 100 GB |
|---|---|---|---|---|
| Mirror (RAID-1) | 1 | 3 | 4 | 200 GB |
| Mirror (RAID-1) | 2 | 5 | 6 | 300 GB |
| RAID-5, vSAN OSA | 1 | 4 | 5 | 133 GB |
| RAID-5, vSAN ESA small | 1 | 3 | 4 | 150 GB |
| RAID-5, vSAN ESA large | 1 | 6 | 6 | 125 GB |
| RAID-6 | 2 | 6 | 7 | 150 GB |

**One host more than the minimum** is the good number. Without it vSAN can't repair itself after a failure.

With fault domains the same numbers count for **racks**, not for hosts.

## Fault domains: racks

Without them vSAN can put both copies of your data in the **same rack**. With them it doesn't.

- At least 3 fault domains, better 4.
- The same number of similar hosts in each.
- A host without a fault domain counts as its own.

```powershell
# look
Get-VsanFaultDomain -Cluster <cluster> | Select-Object Name, VMHost

# create: once for each rack
New-VsanFaultDomain -Name 'Rack-A' -VMHost (Get-VMHost esx01, esx02) -WhatIf
```

On a host: `esxcli vsan faultdomain get`

!!! warning "vSAN may copy a lot of data afterwards"
    Change this in a quiet time, and wait until *Resyncing objects* is empty before the next change.

## Keep VMs apart

Two domain controllers on one host are no protection. A DRS rule keeps them apart:

```powershell
New-DrsRule -Cluster <cluster> -Name 'DC-apart' -KeepTogether $false -VM (Get-VM dc01, dc02) -WhatIf

# all rules
Get-Cluster | Get-DrsRule | Select-Object Name, Enabled, KeepTogether
```

To keep VMs in one rack or site, make a VM group and a host group, and use **should run on**:

```powershell
New-DrsVMHostRule -Name 'App-in-Rack-A' -Cluster <cluster> -VMGroup 'App-VMs' -VMHostGroup 'Rack-A' -Type ShouldRunOn -WhatIf
```

**Be careful with *MustRunOn*.** HA obeys it too. If these hosts fail, the VMs **don't start anywhere**.

## Check

- [ ] No two copies of an important service on the same host or rack
- [ ] Each host has two power lines and two switches
- [ ] One host or fault domain more than the policy needs
- [ ] HA keeps room for the same number of failures as vSAN

Sources: [vSAN fault domains](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/designing-and-sizing-a-virtual-san-cluster/designing-and-sizing-virtual-san-fault-domains.html), [fault domains with ESA](https://blogs.vmware.com/cloud-foundation/2023/06/08/using-fault-domains-in-vsan-esa/), [vSAN design guide](https://www.vmware.com/docs/vmware-vsan-design-guide), [New-VsanFaultDomain](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.storage/commands/new-vsanfaultdomain)

## See also

- [HA admission control](../ha-admission-control/index.md)
- [Host isolation](../host-isolation-response/index.md)
