---
description: "Dell InsightIQ design standards: Simple or Scale, VM and datastore sizing, networking, supported OneFS versions and a build checklist, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - architecture
  - dell
---
# Dell InsightIQ — Design Standards

<div class="kb-summary">
Design standards for Dell InsightIQ 6.4: choosing Simple or Scale, sizing the VM or server and datastore from Dell's installation guide, network and OneFS requirements, and a build checklist.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Choosing Simple or Scale

<!-- b1-iiq -->

```mermaid
flowchart LR
    A{"How many clusters<br/>and nodes?"} -->|"up to 10 / 252"| S["Simple or Scale"]
    A -->|"up to 20 / 504"| L["Scale"]
    A -->|"more"| M["More instances"]
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

| | InsightIQ Simple | InsightIQ Scale |
|---|---|---|
| Limit | 10 clusters or 252 nodes | 20 clusters or 504 nodes |
| Platform | OVA on ESXi 8.0 U3 or 9.0, or Workstation 17 | RHEL 8.10, 9.6 or 10.0; Ubuntu 24.04 LTS; SUSE 15 SP6 (English only) |
| Resources | 8 vCPUs, 16 GB memory | 8 vCPUs, 16 GB, 500 GB disk (up to 252 nodes, 10 clusters); 12 vCPUs, 32 GB, 1 TB (up to 504 nodes, 20 clusters) |
| Datastore | 1.5 TB disk in the OVA (thin provisioning recommended), or NFS | Local or NFS |

## Network

- One static IP address, which is also the web interface address.
- It must reach every monitored cluster, on the same subnet or through a route.
- Open the ports on the [ports page](ports.md).

## Build Checklist

- [ ] Every monitored cluster runs a supported OneFS version, without FIPS or STIG hardening
- [ ] The insightiq user's password is set on each cluster
- [ ] The datastore is sized for your node count and six months of history
- [ ] Ports are open, and port 5001 is free on the InsightIQ host during installation
- [ ] The administrator password meets Dell's password rules

---

## See also

- [Insightiq — How It Works](../how-it-works/)
- [Insightiq — Integrations](../integrations/)
- [Insightiq — Deploy](../../deploy/)
