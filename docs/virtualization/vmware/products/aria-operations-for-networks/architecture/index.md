---
description: "Aria Operations for Networks 6.14 architecture: platform and collector VMs, data sources and sizing, from Broadcom's documentation."
tags:
  - architecture
  - aria-networks
  - vmware

---
# Aria Operations for Networks — Architecture

<div class="kb-summary">
Aria Operations for Networks 6.14 has two VM types: collectors gather data from data sources (vCenter, NSX, switches, firewalls, clouds and flow exporters), and platform VMs (one, or a cluster) process, store and present it.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Overview

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    D["Data sources:<br/>vCenter, NSX, devices,<br/>NetFlow/IPFIX"] --> C["Collector VMs"] --> P["Platform VM(s)"] --> U["Web UI and<br/>/api/ni API"]
```

- [How It Works](how-it-works.md): platform, collectors, data sources
- [Design Standards](design-standards.md): brick sizes and clusters
- [Ports](ports.md): interfaces and where to find port lists
- [Integrations](integrations.md): supported data sources and VCF 9 naming
