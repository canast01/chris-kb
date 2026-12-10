---
description: "Horizon 8 troubleshooting overview: health first, log collection, services and support requests, from Omnissa's documentation."
tags:
  - horizon
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Horizon — Troubleshooting

<div class="kb-summary">
Troubleshooting Omnissa Horizon 8: start with Connection Server health in Horizon Console, then collect logs from the console or the support tool, check the Connection Server services, and open a support request with the log bundle.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```mermaid
flowchart LR
    A["Monitor ><br/>Infrastructure"] --> B["Collect logs"] --> C["Check services"] --> D["Support request<br/>with bundle"]
```

## Pages

- [Common Issues](common-issues.md): symptoms and first checks
- [Diagnostics](diagnostics.md): log levels, log bundles and log locations
- [Escalation](escalation.md): what to gather before calling Omnissa support
- [Known Issues](known-issues.md): documented problems and their fixes
