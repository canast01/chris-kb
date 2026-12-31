---
tags:
  - reference
  - interaction-map
description: "How SDDC Manager, vCenter, NSX, the Aria products and sign-in work together in VCF 5, and what changed in VCF 9."
---
# Management — Interaction Map

<div class="kb-summary">
Who manages whom, and what stops when one part is down.

*Applies to: vSphere 8, NSX 4.x and VCF 5. In VCF 9, names and tools have changed*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "SDDC Manager"
v: "vCenter"
n: "NSX Manager"
h: "ESXi hosts"
l: "Aria Suite Lifecycle"
a: "Aria products"
s -> v: "installs, updates"
s -> n: "installs, updates"
v -> h: "manages"
n -> h: "network settings"
l -> a: "installs, updates"
a -> v: "read data"
```

## If this is down

| Down | Still works | Doesn't work |
|---|---|---|
| SDDC Manager | VMs, vCenter and NSX | Updates and new domains |
| vCenter | VMs and vSphere HA | Moving VMs, DRS, most backups |
| NSX Manager | Existing network and firewall rules | Changes |
| Aria products | Everything else | Their own graphs, logs and requests |

**Running VMs don't need any of them.**

## Who talks to whom

| From | To | For |
|---|---|---|
| SDDC Manager | vCenter, NSX, hosts | Install, update, change passwords and certificates |
| vCenter | Hosts | Manage VMs and settings |
| NSX Manager | vCenter | Learn which hosts and VMs exist |
| NSX Manager | Hosts and Edge nodes | Network and firewall |
| Aria Suite Lifecycle | Aria products | Install and update |
| Aria products | vCenter and NSX | Read data, and create VMs (Automation) |

## Rules

- **Each workload domain has its own vCenter**
- In VCF, change the passwords of its parts **in SDDC Manager**. If you change one by hand, it can't sign in any more
- In VCF, update through SDDC Manager, and not part by part
- Sign-in: vCenter has its own Single Sign-On. The Aria products normally use *Workspace ONE Access*

## VCF 9

Many of these tasks have moved to **VCF Operations**, and the products have new names. Look at the documentation of your version before you use this map.

## See also

- [Network Map](network.md)
- [VCF Cheat Sheet](../cheat-sheets/vcf.md)
- [VCF Architecture](../../virtualization/vmware/products/vmware-cloud-foundation/architecture/index.md)
