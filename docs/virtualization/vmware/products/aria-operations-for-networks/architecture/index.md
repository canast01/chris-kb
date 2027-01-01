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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Data sources:\nvCenter, NSX, devices,\nNetFlow/IPFIX"
n_c: "Collector VMs"
n_p: "Platform VM(s)"
n_u: "Web UI and\n/api/ni API"
n_d -> n_c
n_c -> n_p
n_p -> n_u
```

- [How It Works](how-it-works.md): platform, collectors, data sources
- [Design Standards](design-standards.md): brick sizes and clusters
- [Ports](ports.md): interfaces and where to find port lists
- [Integrations](integrations.md): supported data sources and VCF 9 naming
