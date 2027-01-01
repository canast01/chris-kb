---
tags:
  - vxrail
description: "How the parts of a VxRail cluster belong together, which part to check first for each problem, and where to find the details."
---
# VxRail Technical Deep Dive

<div class="kb-summary">
Which part does what, and where to look first.

*Applies to: VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
m: "VxRail Manager"
v: "vCenter"
h: "Hosts with ESXi"
s: "vSAN: disks of\nall hosts together"
i: "iDRAC: hardware"
m -> v -> h -> s
m -> i -> h
```

## The parts

| Part | Does |
|---|---|
| **VxRail Manager** | A VM. Builds and extends the cluster, updates **everything together** |
| vCenter | Manages hosts and VMs. VxRail Manager appears here as a plug-in |
| ESXi | Runs the VMs |
| vSAN | Makes one datastore from the disks of all hosts |
| iDRAC | Watches the hardware, also when the host is off |

**The most important rule:** update ESXi, vCenter (if VxRail manages it), drivers and firmware **only through VxRail**. The versions are tested together. Single updates break this.

## If a part fails

| Fails | Meanwhile |
|---|---|
| VxRail Manager | VMs keep running. No updates and no new nodes |
| vCenter | VMs keep running, HA works. No DRS, no VxRail functions |
| One host | HA starts its VMs on other hosts |
| iDRAC | VMs keep running. Hardware can't be watched |

## Where to look first

| Problem | Page |
|---|---|
| Update stops | [Update failures](../troubleshooting/lcm-failures.md) |
| VxRail Manager doesn't answer | [Manager not available](../troubleshooting/manager-unavailable.md) |
| Disks or data | [vSAN alerts](../troubleshooting/vsan-alerts.md) |
| Network | [Network alerts](../troubleshooting/network-alerts.md) |
| Hardware | [Hardware](../hardware/index.md) |
| Help from Dell | [Escalation](../troubleshooting/escalation.md) |

**Always check first:** time and names ([DNS and NTP](../../../topics/time-dns-validation/index.md)), free space and expired certificates.

## See also

- [How VxRail works](../architecture/how-it-works.md)
- [Network ports](../architecture/ports.md)
- [Plan an update](../lifecycle/upgrade-planning.md)
