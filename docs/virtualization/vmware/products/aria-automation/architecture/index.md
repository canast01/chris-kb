---
description: "Aria Automation architecture: appliances, services, identity, Lifecycle and load balancers, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-automation
  - vmware

---
# Aria Automation — Architecture

<div class="kb-summary">
How VMware Aria Automation is built: one or three appliances running services on Kubernetes, with Workspace ONE Access (VMware Identity Manager) for identity and Aria Suite Lifecycle for installation and upgrades.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Overview

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Users"
n_lb: "Load balancer VIP\n(clustered only)"
n_a: "Aria Automation\nappliances (1 or 3)"
n_i: "Workspace ONE\nAccess"
n_l: "Aria Suite Lifecycle"
n_c: "Cloud accounts:\nvCenter, NSX, clouds"
n_u -> n_lb
n_lb -> n_a
n_a -> n_i
n_l -> n_a
n_a -> n_c
```

- [How It Works](how-it-works.md): services and objects
- [Design Standards](design-standards.md): sizing, small and large deployments, network ranges
- [Ports](ports.md): Broadcom's port table
- [Integrations](integrations.md): cloud accounts, identity, logs and Orchestrator
