---
description: "Aria Operations architecture: analytics nodes, witness node, cloud proxies, adapters and collector groups, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-operations
  - vmware

---
# Aria Operations — Architecture

<div class="kb-summary">
How VMware Aria Operations is built: an analytics cluster (primary, primary replica, data and witness nodes) that stores and analyzes data, and cloud proxies that collect it through adapters.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Overview

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "vCenter, NSX,\nother endpoints"
n_cp: "Cloud proxies\n(adapters)"
n_ac: "Analytics cluster:\nprimary, replica, data"
n_w: "Witness node\n(CA only)"
n_u: "Users"
n_e -> n_cp
n_cp -> n_ac
n_w -> n_ac {style.stroke-dash: 4}
n_u -> n_ac
```

- [How It Works](how-it-works.md): nodes, adapters, collector groups and policies
- [Design Standards](design-standards.md): sizing, HA and continuous availability
- [Ports](ports.md): where Broadcom publishes port requirements
- [Integrations](integrations.md): adapters, management packs and Aria Operations for Logs
