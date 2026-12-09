---
tags:
  - dell-aiops
  - dell
  - networking
  - firewall
  - ports
  - monitoring
description: "Firewall port reference for Dell AIOps (AI-driven operations platform for Dell infrastructure). Dell AIOps aggregates telemetry from storage, compute, and..."
---
# Dell AIOps — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Dell AIOps (AI-driven operations platform for Dell infrastructure). Dell AIOps aggregates telemetry from storage, compute, and networking components and provides predictive analytics.

*Applies to: Dell AIOps / CloudIQ AIOps*
</div>
![Dell AIOps — Ports and Network Requirements](../../../../../assets/storage-dell-dell-aiops-architecture-ports.svg)

## How data flows

Dell AIOps (formerly CloudIQ) is SaaS. Systems send their data through **secure connect gateway** (on the system or a
gateway VM). VMware, Connectrix and PowerSwitch data goes through the **Dell AIOps Collector**, which sends it through
secure connect gateway or Direct Connect (Dell white paper H15691; Collector Security Configuration Guide).

## Rules

| From | To | Port | Purpose | Source |
|---|---|---|---|---|
| Admin browsers | `aiops.dell.com` | 443 (HTTPS) | Dell AIOps portal | Dell white paper H15691 names `https://aiops.dell.com` |
| Secure connect gateway 5.x VE | Dell servers | 443 and 8443 | Data, alerts, remote support | See [SCG network rules](../../../apex-storage-as-a-service/architecture/ports/) |
| Admin browsers | Secure connect gateway | 5700 | SCG web page | Same page |
| Dell AIOps Collector | vCenter | vCenter API (read-only user) | VMware data | The documents don't give the port; it's the vCenter API |
| Dell AIOps Collector | Connectrix, PowerSwitch | REST API (non-privileged user) | Switch data | The documents don't give the port |

Restrict the Collector VM to a management network that reaches only the systems and ports it needs. Check Dell's
current SCG guide before changing a firewall, because the server list can change.

---

## See also

- [Dell AIOps — Architecture](../how-it-works/)
- [Dell CloudIQ — Ports](../../cloudiq/architecture/ports.md)
