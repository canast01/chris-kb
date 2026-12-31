---
tags:
  - reference
  - interaction-map
description: "How vSAN, storage policies, vSphere Replication, site recovery and VxRail work together, with the replication ports."
---
# Storage — Interaction Map

<div class="kb-summary">
What happens to a write, and how the copy gets to another site.

*Applies to: vSphere 8, NSX 4.x and VCF 5. In VCF 9, names and tools have changed*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
v: "VM writes"
p: "Storage policy:\nhow many copies?"
a: "Host 1" {shape: cylinder}
b: "Host 2" {shape: cylinder}
r: "vSphere Replication"
s: "Other site" {shape: cylinder}
v -> p
p -> a: "at once"
p -> b: "at once"
v -> r: "later"
r -> s
```

## vSAN

- vSAN is part of ESXi. **There's no storage VM in between**
- The **policy** of a VM decides how many copies there are. If you change it, vSAN builds the new layout in the background. That needs space and time
- If vCenter is down, vSAN still reads and writes

| | OSA (older) | ESA (newer) |
|---|---|---|
| Disks | A cache disk and capacity disks, in disk groups | All disks are used the same way, with no cache disk |
| Hardware | Flash, or flash with hard disks | Only NVMe that's on the list for ESA |

## vSphere Replication

It copies single VMs to another site, and works with any storage. The copy is **behind by some minutes**, as you set it.

| Port | From | To |
|---|---|---|
| 31031 TCP | Source host | Replication server on the other site |
| 32032 TCP | Source host | The same, when the traffic is encrypted or uses *enhanced replication* |

The full list depends on the version: [Broadcom's port list](https://knowledge.broadcom.com/external/article/312798/port-numbers-that-must-be-open-for-vsphe.html).

**Site recovery** (Site Recovery Manager, now VMware Live Site Recovery) starts the VMs on the other site in the right order. It doesn't copy data itself. For VMs on vSAN, it normally uses vSphere Replication.

## VxRail

| | VxRail | vSAN on other servers |
|---|---|---|
| Hardware | From Dell, tested as a set | Any server on Broadcom's list |
| Updates | One package for firmware and software | vSphere Lifecycle Manager |

**Don't update single parts of a VxRail by hand.** You can lose support.

## See also

- [Network Map](network.md)
- [vSAN Cheat Sheet](../cheat-sheets/vsan.md)
- [vSAN Architecture](../../virtualization/vmware/products/vsan/architecture/index.md)
