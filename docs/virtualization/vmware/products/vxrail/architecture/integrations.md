---
tags:
  - architecture
  - vmware
  - vxrail
description: "What VxRail connects to: vCenter, Dell support, external storage for dynamic nodes, Dell AIOps, NSX, backup tools and the VxRail API."
---
# VxRail — Integrations

<div class="kb-summary">
What VxRail connects to, and what you must look after yourself.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "VxRail Manager"
c: "vCenter:\nVxRail is a plug-in"
s: "Dell support"
a: "Dell AIOps,\ncentral updates"
x: "External storage"
c -> v
v -> s
v -> a
v -> x
```
## Connections

| What | How |
|---|---|
| vCenter | VxRail Manager is a plug-in. You see VxRail below the cluster and the hosts |
| Dell support | directly, or through the **secure connect gateway**. See **VxRail > Support** for the last contact |
| Many clusters | Dell's cloud service (*SaaS multicluster management*) shows and updates them together |
| Dell AIOps | shows its health information in VxRail |
| External storage | for dynamic nodes: PowerStore, PowerMax, Unity, PowerFlex, FC, or another vSAN |
| Extra datastores | NFS, or iSCSI with more than one path |
| API | `https://<vxrail-manager>/rest/vxm/v1/`. See [CLI reference](../operations/cli-reference.md) |

## Look After These Yourself

- **NSX** isn't part of a VxRail update. Check Broadcom's list of versions that work together **before** each VxRail update
- **Backup:** your backup tool saves the VMs through vCenter. VxRail Manager and vCenter need their **own** backup: [Backup and Restore](../operations/backup-restore.md)

Sources: Dell *VxRail 8.0.x Administration Guide* (Rev. 15, June 2026), *Release Notes* (to 8.0.390) and *RESTful API Cookbook* (August 2020). Nothing was run on a real system.

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Ports](ports.md)
