---
description: "Aria Automation ports: 443, 8008 health monitor, 22, and cluster ports 6443, 2379, 2380, 10250, UDP 8285, 500 and 4500, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - vra
  - networking
  - firewall
  - ports
  - vmware

---
# Aria Automation — Ports

<div class="kb-summary">
Ports for VMware Aria Automation 8.18 from Broadcom's reference architecture: HTTPS 443 for users and between components, 8008 for load balancer health checks, SSH 22, and the cluster's internal ports between appliances.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Ports

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    U["Users"] -->|"443"| LB["Automation VIP"] -->|"443, health 8008"| A["Automation appliances"]
    A -->|"443"| I["vIDM VIP"]
    L["Lifecycle"] -->|"22, 443"| A
    A <-->|"cluster ports"| A2["Other appliances"]
```

| From | To | Ports |
|---|---|---|
| Users | Automation load balancer VIP | HTTPS 443 |
| Load balancer | Automation appliances | HTTPS 443; health monitor 8008 |
| Automation appliances | VMware Identity Manager VIP | HTTPS 443 |
| Aria Suite Lifecycle | Automation and VMware Identity Manager appliances | SSH 22, HTTPS 443 |
| Automation appliance | Other Automation appliances (cluster) | 6443, 2379, 2380, 10250, SSH 22, UDP 8285, UDP 500, UDP 4500 |
| Automation appliance | ESXi hosts | 443 |

Endpoints you add as cloud accounts need their own ports (for example vCenter on 443).

---

## See also

- [Aria Automation — Architecture](../how-it-works/)
- [Aria Automation — Deploy](../../deploy/)
- [Aria Automation — Operations](../../operations/)
- [Aria Suite Lifecycle — Ports](../../aria-suite-lifecycle/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [NSX — Ports](../../nsx/architecture/ports.md)
