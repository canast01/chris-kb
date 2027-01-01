---
tags:
  - learning-path
  - vmware
description: "In which order to learn the VMware products, what to understand in each, and where to start."
---
# VMware — Learning Path

<div class="kb-summary">
In which order to learn the VMware products, and what you should understand in each.

*Applies to: vSphere 9.x and 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "1. vCenter"
e: "2. ESXi"
s: "3. vSAN"
n: "4. NSX"
o: "5. VCF Operations"
v -> e
e -> s
e -> n
s -> o
n -> o
```


vSAN and NSX both run inside ESXi. So learn ESXi first. Skip vSAN or NSX if you don't use them.

| Step | Understand this | Start here |
|---|---|---|
| 1. vCenter | Clusters, HA, DRS and rights. And what still works without it | [vCenter](../../products/vcenter/learning-path/index.md) |
| 2. ESXi | How machines share processor, memory, network and storage | [ESXi](../../products/esxi/learning-path/index.md) |
| 3. vSAN | Policies, copies, and why you wait before you restart a host | [vSAN](../../products/vsan/learning-path/index.md) |
| 4. NSX | Networks, gateways, and the firewall at each machine | [NSX](../../products/nsx/learning-path/index.md) |
| 5. VCF Operations | What is normal, what will be full, and which alarms count. Its old name is Aria Operations | [Operations](../../products/aria-operations/learning-path/index.md) |

Then, if you need them: [VMware Cloud Foundation](../../products/vmware-cloud-foundation/learning-path/index.md), [Site Recovery Manager](../../products/srm/learning-path/index.md), [VxRail](../../products/vxrail/learning-path/index.md), [Horizon](../../products/horizon/learning-path/index.md) and [PowerCLI](../../products/powercli/learning-path/index.md).

## Check Yourself

You know the basics when you can answer these:

- [ ] vCenter is down. What do you tell the users?
- [ ] A host is grey in vCenter. Are its machines still running?
- [ ] A host failed. When can you safely restart the next one?
- [ ] Two machines can't reach each other. Is it the network or a firewall rule?
- [ ] Which password or key do you need to restore everything from nothing?

## See also

- [VMware — Questions](../../operations/faq.md)
- [VMware — Runbooks](../../operations/runbooks/index.md)
