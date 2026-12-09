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

```mermaid
flowchart LR
    U["Users"] --> LB["Load balancer VIP<br/>(clustered only)"] --> A["Aria Automation<br/>appliances (1 or 3)"]
    A --> I["Workspace ONE<br/>Access"]
    L["Aria Suite Lifecycle"] --> A
    A --> C["Cloud accounts:<br/>vCenter, NSX, clouds"]
```

- [How It Works](how-it-works.md): services and objects
- [Design Standards](design-standards.md): sizing, small and large deployments, network ranges
- [Ports](ports.md): Broadcom's port table
- [Integrations](integrations.md): cloud accounts, identity, logs and Orchestrator
