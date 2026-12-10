---
description: "VxRail 8.0.x integrations: external storage, Dell connectivity, SaaS multicluster management and the API, from Dell's documentation."
tags:
  - architecture
  - vmware
  - vxrail

---
# VxRail — Integrations

<div class="kb-summary">
What VxRail integrates with: external storage for dynamic nodes (PowerStore, PowerMax, Unity, PowerFlex, FC, vSAN HCI Mesh), NFS and iSCSI datastores, Dell service connectivity (direct or secure connect gateway), SaaS multicluster management, Dell AIOps, and the VxRail REST API.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Integrations

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    V["VxRail Manager"] --> S["Dell support:<br/>direct or secure<br/>connect gateway"]
    V --> E["External storage"]
    V --> A["VxRail API"]
```

| Integration | Detail |
|---|---|
| External storage (dynamic nodes) | PowerStore, PowerMax, Unity, PowerFlex, FC, another vSAN cluster through HCI Mesh |
| Extra datastores | NFS, or VMFS over iSCSI (with multipathing) |
| Service connectivity | Direct to Dell, or through secure connect gateway; heartbeat shown in VxRail Manager |
| SaaS multicluster management | Central data collection, monitoring and upgrades across clusters |
| Dell AIOps | Infrastructure Observability information shown in VxRail |
| VxRail API | `https://<vxrail-manager>/rest/vxm/v1/...` |
| RecoverPoint for VMs | Supported among other applications |

---

## See also

- [VxRail — How It Works (VMware Platform)](../how-it-works/)
- [VxRail — Deploy](../../deploy/)
