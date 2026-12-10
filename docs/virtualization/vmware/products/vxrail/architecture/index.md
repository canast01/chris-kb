---
description: "VxRail 8.0.x architecture: nodes, VxRail Manager, cluster types and vCenter options, from Dell's documentation."
tags:
  - architecture
  - vxrail

---
# VxRail — Architecture

<div class="kb-summary">
How VxRail is built: PowerEdge-based nodes running ESXi and vSAN (OSA or ESA), VxRail Manager as a vCenter plug-in, top-of-rack switches, and cluster types from 2-node to 64-node standard clusters, dynamic nodes, stretched clusters and satellite nodes.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    N["VxRail nodes:<br/>ESXi + vSAN"] --> V["vCenter with<br/>VxRail Manager plug-in"]
    T["ToR switches"] --> N
    V --> L["Lifecycle, health,<br/>expansion"]
```

- [How It Works](how-it-works.md): components, discovery and failure tolerance
- [Design Standards](design-standards.md): cluster types and vCenter options
- [Ports](ports.md): VxRail-specific services and ports
- [Integrations](integrations.md): dynamic nodes, external storage, Dell services
