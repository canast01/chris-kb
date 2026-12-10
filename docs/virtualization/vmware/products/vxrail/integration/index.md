---
description: "VxRail integration notes: vCenter plug-in, Dell connectivity, SaaS management, AIOps, external storage and backups, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Integration Notes

<div class="kb-summary">
How VxRail fits with other systems, from Dell's guides: VxRail Manager as a vCenter plug-in, Dell service connectivity (direct or secure connect gateway), SaaS multicluster management, Dell AIOps, external storage for dynamic nodes, NFS and iSCSI datastores, and backup products through vCenter.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page described menu paths, bundle contents and SupportAssist steps we couldn't find in Dell's
documents; they've been replaced.

```mermaid
flowchart LR
    V["VxRail Manager<br/>(vCenter plug-in)"] --> D["Dell connectivity"]
    V --> S["SaaS multicluster,<br/>AIOps"]
    V --> E["External storage"]
```

## Notes

| Integration | Detail |
|---|---|
| vCenter | VxRail Manager runs as a plug-in; VxRail views appear under the cluster and hosts |
| Dell services | Service connectivity direct or through secure connect gateway; heartbeat under VxRail > Support |
| SaaS multicluster management | Central monitoring, analytics and upgrades |
| Dell AIOps | Infrastructure Observability information shown in VxRail |
| External storage | Dynamic nodes: PowerStore, PowerMax, Unity, PowerFlex, FC, vSAN HCI Mesh; also NFS and iSCSI datastores |
| NSX | Not part of the VxRail bundle; follow Broadcom's NSX documentation and its compatibility guide |
| Backups | VMs are protected through vCenter like any vSphere cluster; back up VxRail Manager and vCenter separately ([Backup and Restore](../operations/backup-restore.md)) |
