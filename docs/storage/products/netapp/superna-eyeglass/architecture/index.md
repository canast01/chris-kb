---
description: "Superna Eyeglass architecture: the appliance, its connections to PowerScale, and where to read about failover types, ports and sizing."
tags:
  - architecture
  - dell
---
# Superna Eyeglass — Architecture

<div class="kb-summary">
The Superna Eyeglass appliance is a virtual machine that talks to each Dell PowerScale cluster over the OneFS API (port 8080) and SSH, tracks SyncIQ policies and their shares, exports and quotas, reports DR readiness and runs failovers.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Overview

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```mermaid
flowchart LR
    E["Eyeglass appliance<br/>(VM)"] -->|"OneFS API 8080, SSH 22"| A["PowerScale<br/>source cluster"]
    E -->|"OneFS API 8080, SSH 22"| B["PowerScale<br/>target cluster"]
    A -->|"SyncIQ"| B
    U["Admins (browser 443)"] --> E
```

- [How It Works](how-it-works.md): readiness, failover types and the failover wizard
- [Ports](ports.md): Superna's firewall table
- [Design Standards](design-standards.md): appliance sizing and failover planning
- [Integrations](integrations.md): PowerScale, Active Directory, DNS, email and phone-home
