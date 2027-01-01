---
description: "Dell InsightIQ architecture: Simple and Scale deployment options, monitoring limits and connections to PowerScale, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - architecture
  - dell
---
# Dell InsightIQ — Architecture

<div class="kb-summary">
InsightIQ architecture from Dell's 6.4.0 installation guide: InsightIQ Simple (one VM from an OVA) and InsightIQ Scale (one Linux VM or server), the clusters each can monitor, and how InsightIQ connects to PowerScale.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Overview

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "InsightIQ Simple\n(OVA)"
n_p: "PowerScale\nclusters"
n_c: "InsightIQ Scale\n(Linux)"
n_s -> n_p
n_c -> n_p
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

| Option | Runs on | Monitors up to |
|---|---|---|
| InsightIQ Simple | One VM deployed from an OVA (ESXi 8.0 U3 or 9.0, or VMware Workstation 17) | 10 clusters or 252 nodes |
| InsightIQ Scale | One Linux VM or physical server (RHEL, SUSE or Ubuntu) | 20 clusters or 504 nodes |

To monitor more, deploy more InsightIQ instances.

## Pages

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Ports](ports.md)
- [Integrations](integrations.md)
