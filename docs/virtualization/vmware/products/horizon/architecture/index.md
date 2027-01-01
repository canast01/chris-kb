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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "Horizon Client\nor browser"
n_u: "Unified Access\nGateway (external)"
n_cs: "Connection Servers\n(pod)"
n_a: "Horizon Agent on\ndesktops, RDS hosts"
n_v: "vCenter\n(resource blocks)"
n_c -> n_u
n_u -> n_cs
n_c -> n_cs: "internal"
n_cs -> n_a
n_cs -> n_v
```

- [How It Works](how-it-works.md): components and brokering
- [Design Standards](design-standards.md): pod, block and gateway limits
- [Ports](ports.md): Connection Server firewall rules
- [Integrations](integrations.md): vCenter, Active Directory, Omnissa Access and event logging
