---
tags:
  - vmware
  - aria
  - architecture
description: "How Aria Automation, Aria Operations, Logs, Networks, Tanzu and Horizon connect to vCenter and NSX, with ports and accounts."
---
# Automation — Interaction Map

<div class="kb-summary">
What Aria, Tanzu and Horizon do with vCenter and NSX, and what breaks when an account changes.

*Applies to: VMware Aria 8.18, Horizon 8. In VCF 9, names and tools have changed*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Aria Automation,\nHorizon, Tanzu"
o: "Aria Operations,\nNetworks"
v: "vCenter and\nNSX Manager"
h: "ESXi hosts, VMs"
l: "Aria Operations\nfor Logs"
a -> v: "create and\ndelete VMs"
o -> v: "read"
v -> h
h -> l: "send logs"
```

## Who Talks to Whom

| From | To | Port | For |
|---|---|---|---|
| Aria Automation | vCenter, NSX | 443 | Create VMs and networks |
| Aria Operations | vCenter, NSX | 443 | Read measurements |
| Aria Operations for Networks | vCenter, NSX | 443 | Read the setup. Hosts send it network flows |
| Hosts, vCenter, VMs | Aria Operations for Logs | 514, 1514, 6514, 9000, 9543 | Send logs |
| Horizon Connection Server | vCenter | 443 | Create, start and delete desktops |
| Tanzu Supervisor | vCenter, NSX | 443 | Create Kubernetes clusters |

Ports for Logs: [list with explanation](../../virtualization/vmware/products/aria-operations-for-logs/architecture/ports.md). Prefer the encrypted ones: 1514, 6514 or 9543.

## Two Kinds of Tools

- **Tools that only read:** Operations, Networks, Logs. Give them a read-only account
- **Tools that create and delete:** Automation, Horizon, Tanzu. **Treat their accounts like admin accounts**

!!! warning "Before you change a password"
    These tools sign in to vCenter with stored passwords. If you change one only in vCenter, the tool keeps trying the old one. Then it stops working, and can lock the account. Change it in both places, one after the other.

## If vCenter Is Down

| Product | What happens |
|---|---|
| Aria Automation | New orders fail. Existing VMs run |
| Aria Operations | A gap in the graphs |
| Horizon | People can normally still use desktops that are on. New ones can't be created |
| Tanzu | Running apps go on. Changes to clusters wait |

**Delete VMs in the tool that made them,** not in vCenter. Otherwise the tool's list is wrong afterwards.

## See also

- [Which Aria product?](../decision-trees/aria-selection.md)
- [Aria Automation ports](../../virtualization/vmware/products/aria-automation/architecture/ports.md)
- [Horizon](../../virtualization/vmware/products/horizon/index.md)
- [Management map](management.md)
