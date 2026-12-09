---
tags:
  - architecture
  - dell
description: "How Dell AIOps works: connectivity, the Collector, the proactive health score, analytics and data flow."
---
# Dell AIOps — How It Works

<div class="kb-summary">
How Dell AIOps works: connectivity, the Collector, the proactive health score, analytics and data flow.

*Applies to: Dell AIOps*
</div>
![Dell AIOps — How It Works](../../../../../assets/storage-dell-dell-aiops-architecture-how-it-works.svg)

Dell AIOps (formerly CloudIQ, for a time APEX AIOps) is Dell's cloud-based monitoring and analytics application for
Dell servers, storage, hyperconverged, data protection and network systems, with VMware integration. It is free for
systems with a valid ProSupport (or higher) contract and runs on Dell Private Cloud (4-hour disaster recovery SLO).
Source: Dell white paper "Dell AIOps: A Detailed Review" (H15691).

## Architecture

| Component | Role |
|---|---|
| Your Dell systems | Send their data through secure connect gateway, set up from each system's own management tool |
| Dell AIOps Collector (vApp, optional) | Collects VMware vCenter (read-only user), Connectrix and PowerSwitch (non-privileged user) data and sends it through secure connect gateway or Direct Connect |
| Dell AIOps portal (`https://aiops.dell.com`) | Health scores, health issues, alerts, capacity and performance analytics, reports, cybersecurity, integrations |
| Outbound integrations | Per-user email, webhooks, read-only REST API |

## Proactive health score

Each system gets a score from 100 to 0: **100 minus the single issue with the greatest impact**, across five
categories: Components, Configuration, Capacity, Performance and Data Protection. Good is 95 to 100, Fair 71 to 94,
Poor 0 to 70. Every health issue has a recommended remediation.

## Analytics

- **Performance anomaly detection:** compares current metrics with historical values and flags values outside the
  normal range (all storage platforms, networking devices, PowerEdge).
- **Performance impact detection:** checks latency increases against IOPS and bandwidth to tell a workload change from
  contention for resources, and names the storage objects most likely causing it (PowerMax/VMAX, PowerStore, VxRail,
  Unity XT, PowerScale, PowerFlex).
- **Capacity full prediction:** daily analysis; predicts, within a quarter, when capacity will be full (Imminent, Full,
  within a week, month or quarter).
- **Capacity anomaly detection:** hourly analysis for sudden surges in capacity use.
- **Reclaimable storage:** in the Optimize menu.
- **Cybersecurity:** security risk, misconfigurations, advisories and ransomware incidents for supported systems.

The paper doesn't describe a "configuration drift" model, ranked root-cause lists, alert acknowledgement in Dell AIOps
or model feedback, so this page no longer claims them.

## Data flow

1. Each system (or the Collector) sends data to Dell through secure connect gateway.
2. Dell AIOps calculates health scores, health issues, forecasts and anomalies.
3. Users see the results in the portal; alerts come from the systems themselves and are acknowledged there.
4. Users who subscribed get email; webhooks send events to other tools; scripts read data through the REST API.

How often data is collected depends on the system type; the paper doesn't give one interval for all systems.

---

## See also

- [Dell Aiops — Design Standards](../design-standards/)
- [Dell Aiops — Integrations](../integrations/)
- [Dell Aiops — Deploy](../../deploy/)
