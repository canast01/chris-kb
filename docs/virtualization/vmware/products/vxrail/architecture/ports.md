---
description: "VxRail 8.0.x ports: VxRail Manager and node services, and where to find vSphere port lists, from Dell's documentation."
tags:
  - vxrail
  - networking
  - firewall
  - ports
  - dell
  - vsphere

---
# VxRail — Ports

<div class="kb-summary">
VxRail-specific services and ports from Dell's security guide: SSH 22 and HTTPS 443, platformsvc on 39090, election on 35252, Loudmouth on 35353 and l3proxyserver on 38008, plus the vSphere and vSAN ports from Broadcom.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## VxRail Ports

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Admin"] -->|"443"| M["VxRail Manager,<br/>vCenter"]
    A -->|"22"| M
    M <-->|"35353 Loudmouth"| N["ESXi nodes"]
    M <-->|"39090 platformsvc"| N
```

| Service | Port |
|---|---|
| SSH | 22 |
| HTTPS (UI, VxRail API) | 443 |
| platformsvc | 39090 |
| election | 35252 |
| Loudmouth | 35353 |
| l3proxyserver | 38008 |

The ESXi firewall allows these for VxRail. For vSphere and vSAN ports see
[ports.broadcom.com](https://ports.broadcom.com/); for the full VxRail list see Dell's **VxRail Security Configuration
Guide**.

---

## See also

- [VxRail — Architecture](../how-it-works/)
- [VxRail — RASR](../../rasr/)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [ESXi — Ports](../../esxi/architecture/ports.md)
- [vSAN — Ports](../../vsan/architecture/ports.md)
- [NSX — Ports](../../nsx/architecture/ports.md)
