---
description: "Aria Suite Lifecycle architecture: the appliance, its services, environments and managed products, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-lcm
  - vmware

---
# Aria Suite Lifecycle — Architecture

<div class="kb-summary">
How VMware Aria Suite Lifecycle is built: one appliance with the Lifecycle Operations, Locker, Identity and Tenant Management, Content Management and Marketplace services, managing Aria products in environments on vCenter.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Overview

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    L["Aria Suite Lifecycle<br/>appliance"] --> V["vCenter<br/>(deploys VMs)"]
    L --> A["Aria Automation,<br/>Orchestrator"]
    L --> O["Aria Operations,<br/>Ops for Logs, Networks"]
    L --> I["VMware Identity<br/>Manager 3.3"]
```

- [How It Works](how-it-works.md): services, environments and requests
- [Design Standards](design-standards.md): requirements and supported products
- [Ports](ports.md): Broadcom's port tables
- [Integrations](integrations.md): vCenter, VMware Identity Manager, cloud services and content endpoints
