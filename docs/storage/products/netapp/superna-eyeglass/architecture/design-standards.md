---
description: "Superna Eyeglass design standards: 4 vCPU, 24 GB RAM, 198 GB disk, supported OneFS versions, failover type choice and failover planning, from Superna's 2.15.1 documentation."
tags:
  - architecture
  - dell
---
# Superna Eyeglass — Design Standards

<div class="kb-summary">
Design standards for Superna Eyeglass Disaster Recovery Edition 2.15.1: appliance sizing, supported hypervisors and OneFS versions, choosing a failover type, and SyncIQ settings Superna recommends before a planned failover.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Appliance

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Size the appliance"
n_b: "Check OneFS\nsupport"
n_c: "Choose failover\ntype"
n_d: "Plan and\nrehearse"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Item | Superna's requirement |
|---|---|
| CPU and memory | 4 vCPU, 24 GB RAM; more RAM for more than 10 clusters or 20,000 objects |
| Disk (VMware) | 58 GB OS plus 140 GB, 198 GB in all |
| Clusters | Up to 22 per appliance |
| Hypervisors | VMware, Hyper-V (VHDX), Nutanix (QCOW) |
| Appliance OS (2.15.1) | openSUSE Leap 16 |
| Browser | Google Chrome, under 15 ms from the appliance |

## OneFS Support (2.15.1)

Supported: OneFS 9.5.x and 9.7.x to 9.15.x. Not supported: 9.6.x, and 9.4.x and older. Check Superna's
[platform support page](https://docs.superna.io/reference/superna_software/platform_support/) for your release. Dell ECS
isn't supported for DR.

## Choosing a Failover Type

Use DFS mode for SMB where clients use DFS; access zone failover where SmartConnect names and SPNs must move; SyncIQ
policy failover for NFS with fewer than 30 hosts. See [How It Works](how-it-works.md).

## Before a Planned Failover

Superna's failover planning guide recommends, among other things:

- Write a runbook, and send support logs to Superna 7 days ahead as a planned failover case
- Upgrade to the latest Eyeglass release, and test failover beforehand
- Compare share, export and quota counts on both clusters, and check dual DNS delegation
- Set SyncIQ schedules to 15 minutes or less, and run policies an hour before
- Stop SMB and NFS writes during the failover

[Failover planning guide](https://docs.superna.io/dellcyber/disasterrecovery/prerequisites/design_guide/failover_planning/)

---

## See also

- [Superna Eyeglass — How It Works](../how-it-works/)
- [Superna Eyeglass — Integrations](../integrations/)
- [Superna Eyeglass — Deploy](../../deploy/)
