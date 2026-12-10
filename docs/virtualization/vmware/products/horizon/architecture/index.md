---
description: "Horizon 8 architecture: Connection Server, Horizon Agent, Client, Unified Access Gateway, Enrollment Server, pods and blocks, from Omnissa's documentation."
tags:
  - architecture
  - horizon
  - vmware

---
# Horizon — Architecture

<div class="kb-summary">
How Omnissa Horizon 8 is built: Connection Servers broker users to machines running Horizon Agent, Unified Access Gateway handles external access, vCenter provides capacity, and pods of up to seven Connection Servers scale out with Cloud Pod Architecture.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Overview

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```mermaid
flowchart LR
    C["Horizon Client<br/>or browser"] --> U["Unified Access<br/>Gateway (external)"] --> CS["Connection Servers<br/>(pod)"]
    C -->|"internal"| CS
    CS --> A["Horizon Agent on<br/>desktops, RDS hosts"]
    CS --> V["vCenter<br/>(resource blocks)"]
```

- [How It Works](how-it-works.md): components and brokering
- [Design Standards](design-standards.md): pod, block and gateway limits
- [Ports](ports.md): Connection Server firewall rules
- [Integrations](integrations.md): vCenter, Active Directory, Omnissa Access and event logging
