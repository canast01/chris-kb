---
tags:
  - reference
  - interaction-map
description: "How a packet travels from one VM to another and to the outside with NSX: segment, firewall, tunnel, Edge node and router."
---
# Network — Interaction Map

<div class="kb-summary">
The way of a packet, from a VM to another one and to the outside.

*Applies to: vSphere 8, NSX 4.x and VCF 5. In VCF 9, names and tools have changed*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
v: "VM"
f: "Firewall at the\nVM's network card"
t: "Tunnel address (TEP)\nof the host"
h: "Other host,\nthen the other VM"
e: "Edge node\n(Tier-0 gateway)"
r: "Physical router"
v -> f -> t
t -> h: "Geneve"
t -> e: "Geneve"
e -> r: "BGP"
```

## The way, step by step

1. The packet leaves the VM. **The firewall checks it right there,** before it reaches any network.
2. Is the other VM on the same host? Then it stays inside the host.
3. If not, the host packs it into a **Geneve** tunnel (UDP 6081) to the other host.
4. To the outside, it goes to an **Edge node**, and from there to the physical router.

## Who talks to whom

| From | To | For |
|---|---|---|
| NSX Manager | Hosts and Edge nodes | Settings. No VM traffic goes through it |
| vCenter | Distributed switch on each host | Port groups and uplinks |
| Host TEP | Host TEP and Edge TEP | Traffic between VMs, in tunnels |
| Tier-0 gateway on the Edge node | Physical router | Routes with BGP. BFD notices a broken link quickly |

## Rules

- The tunnel network needs an MTU of **at least 1600** on the whole way
- A host's TEP is a VMkernel address that **NSX creates**. It isn't a port group that you make
- NSX for vSphere called it *VTEP* and used VXLAN. Today it's **TEP** and Geneve

## Does the tunnel work?

On a host, with the TEP address of another host:

```bash
vmkping ++netstack=vxlan -d -s 1572 <address_of_the_other_TEP>
```

The network stack is still called `vxlan`, although it carries Geneve. `-d` means that the packet may not be split.

## See also

- [Storage Map](storage.md)
- [NSX Cheat Sheet](../cheat-sheets/nsx.md)
- [NSX Architecture](../../virtualization/vmware/products/nsx/architecture/index.md)
