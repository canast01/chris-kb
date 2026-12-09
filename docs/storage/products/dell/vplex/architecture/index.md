---
tags:
  - architecture
  - dell
description: "Dell VPLEX architecture: Local and Metro, the storage object hierarchy, detach rules and Cluster Witness, integrations and design standards."
---
# VPLEX — Architecture

<div class="kb-summary">
Dell VPLEX virtualises LUNs from back-end arrays and presents them to hosts as virtual volumes. VPLEX Local works within one site; VPLEX Metro joins two clusters at synchronous distance (the CLI guide's limits give a 5 ms maximum WAN round-trip time), with an optional Cluster Witness.

*Applies to: VPLEX*
</div>


<div class="kb-grid kb-grid-3">
  <a class="kb-card" href="how-it-works/">
    <div class="kb-card-icon">⚙️</div>
    <div class="kb-card-title">How It Works</div>
    <div class="kb-card-desc">Storage object hierarchy, write-through cache, detach rules and Cluster Witness, and connectivity.</div>
  </a>
  <a class="kb-card" href="integrations/">
    <div class="kb-card-icon">🔗</div>
    <div class="kb-card-title">Integrations</div>
    <div class="kb-card-desc">Back-end arrays, hosts and vSphere, RecoverPoint, call-home and SNMP.</div>
  </a>
  <a class="kb-card" href="design-standards/">
    <div class="kb-card-icon">📐</div>
    <div class="kb-card-title">Design Standards</div>
    <div class="kb-card-desc">Naming, storage views and zoning, Metro requirements, and a go-live checklist.</div>
  </a>
</div>

## Deployment Models

From Dell's GeoSynchrony 6.2 SP2 P1 release notes and CLI guide:

| Model | What it is | Notes |
|---|---|---|
| VPLEX Local | One cluster at one site | Simpler management and non-disruptive data mobility across arrays |
| VPLEX Metro | Two clusters at synchronous distance | Maximum WAN round-trip time 5 ms (CLI guide limits); optional Cluster Witness in a third failure domain |

See [How It Works](how-it-works.md) for details.

