---
description: "Aria Operations for Logs architecture: appliance, cluster, integrated load balancer, sizing and ports, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-logs
  - vmware

---
# Aria Operations for Logs — Architecture

<div class="kb-summary">
How VMware Aria Operations for Logs is built: a Photon OS virtual appliance that receives syslog and Ingestion API traffic, stores and indexes it, and serves searches, dashboards and alerts. Production deployments are clusters of at least three nodes on one Layer 2 network, fronted by the integrated load balancer.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Overview

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "ESXi, vCenter, VMs,\nagents"
n_i: "Integrated load\nbalancer (VIP)"
n_p: "Primary node"
n_w1: "Worker node"
n_w2: "Worker node"
n_u: "Users (443)"
n_s -> n_i: "syslog 514/1514/6514,\nAPI 9000/9543"
n_i -> n_p
n_i -> n_w1
n_i -> n_w2
n_u -> n_i
```

- [How It Works](how-it-works.md): ingestion, the event life cycle, retention and archiving
- [Design Standards](design-standards.md): sizing presets and cluster rules
- [Ports](ports.md): Broadcom's firewall recommendations
- [Integrations](integrations.md): vSphere, Aria Operations, Active Directory and forwarding
