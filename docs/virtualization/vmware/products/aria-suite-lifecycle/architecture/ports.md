---
description: "Aria Suite Lifecycle ports: appliance 443 and 22, CAP 8000, outbound 443, and ports to Aria products, VMware Identity Manager, vCenter and ESXi, from Broadcom's 8.18 documentation."
tags:
  - aria-suite-lifecycle
  - vrslcm
  - networking
  - firewall
  - ports
  - vmware

---
# Aria Suite Lifecycle — Ports

<div class="kb-summary">
The ports VMware Aria Suite Lifecycle 8.18 needs, from Broadcom's tables: 443 and 22 on the appliance, 8000 for the Common Appliance Platform, outbound 443 to VMware cloud services, and the ports it uses to reach each managed product.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Appliance

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Every appliance also needs NTP and DNS. ICMP must be allowed between Aria Suite Lifecycle and the products
it manages.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Admins"
n_l: "Aria Suite Lifecycle"
n_c: "VMware cloud services"
n_p: "Managed products,\nvCenter, ESXi"
n_u -> n_l: "443, 22"
n_l -> n_c: "443 outbound"
n_l -> n_p: "see table"
```

| Port | Use |
|---|---|
| 443 | Web interface and API |
| 22 | SSH and SFTP |
| 8000 | Common Appliance Platform (CAP), used for product installs and upgrades |
| 443 outbound | Marketplace, updates, compatibility, patch repository, VMware Cloud and subscriptions APIs. Lifecycle always starts these connections |

## To Managed Products

| Product | Ports (TCP unless stated) |
|---|---|
| Aria Automation | 8008, 443, 22 |
| Aria Operations (analytics and remote collectors) | 443, 22 |
| Aria Operations for Logs | 443, 9543, 16520, 22 |
| Aria Operations for Networks | 443, 22 |
| VMware Identity Manager | 8443, 443, 22; clusters also 5432, 9999, 9898, 9000 and 9694/UDP (KB 79163) |
| Aria Automation Orchestrator, vCenter, ESXi, GitLab | 443 |

---

## See also

- [Aria Suite Lifecycle — Architecture](../how-it-works/)
- [Aria Suite Lifecycle — Deploy](../../deploy/)
- [Aria Automation — Ports](../../aria-automation/architecture/ports.md)
- [Aria Operations — Ports](../../aria-operations/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
