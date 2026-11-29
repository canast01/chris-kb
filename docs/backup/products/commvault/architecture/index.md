---
tags:
  - architecture
  - commvault
description: "Commvault architecture reference — CommServe topology, MediaAgent deduplication, storage library types, multi-site design, and port requirements."
---
# Commvault — Architecture

<div class="kb-summary">
Commvault architecture reference — CommServe topology, MediaAgent deduplication, storage library types, multi-site design, and port requirements.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

![Commvault — Architecture — Diagram](../../../../assets/backup-commvault-architecture-diagram.svg)


![Commvault Architecture](../../../../assets/commvault-architecture-overview.svg)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>CommServe topology, MediaAgent dedup, storage library types, multi-site design, and port requirements.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>VMware, cloud storage, NDMP, and third-party integrations.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, retention schedule, DDB standards, and VMware backup settings.</span></a>
</div>

| Component | Role |
|---|---|
| CommServe | Command and control; SQL DB; HA pair for critical environments |
| MediaAgent | Data movement and deduplication (DDB); one DDB per storage pool |
| Client | Backup agent (Windows, Linux, VSA for VMware vSphere) |
| Command Center | Web UI (ports 80/443); the Java CommCell Console uses port 8401 |

