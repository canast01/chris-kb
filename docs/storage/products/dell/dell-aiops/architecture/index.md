---
tags:
  - architecture
  - dell
description: "How Dell AIOps (formerly CloudIQ) is built: the gateway, the Collector, the cloud service, and the ports they need."
---
# Dell AIOps — Architecture

<div class="kb-summary">
Dell AIOps runs in Dell's cloud. Your systems send it health data, mostly through a gateway on your network, and it shows scores, issues and predictions.

*Applies to: Dell AIOps*
</div>

![Dell AIOps — Architecture — Diagram](../../../../../assets/storage-dell-dell-aiops-architecture-diagram.svg)
![Dell AIOps Architecture](../../../../../assets/dell-aiops-architecture-overview.svg)

<div class="kb-grid kb-grid-4">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>The path of the data, how often it updates, how long it's kept, and health scores.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Sending events to ServiceNow.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>What you need first, and a setup checklist.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Firewall rules for the gateway, the Collector and your browser.</span></a>
</div>

---

## Component Roles

| Component | Role |
|---|---|
| Dell AIOps portal (`https://aiops.dell.com`, formerly CloudIQ) | SaaS portal: health scores, health issues, alerts, analytics, reports |
| Secure connect gateway | Sends each system's data to Dell; set up from the system's own management tool |
| Dell AIOps Collector (vApp) | Collects VMware, Connectrix and PowerSwitch data |
| Dell AIOps analytics (Dell Private Cloud) | Health scores, anomaly and impact detection, capacity predictions (Dell white paper H15691) |

## See also

- [Deploy](../deploy/index.md)
- [Secure Connect Gateway](../../secure-connect-gateway/index.md)

