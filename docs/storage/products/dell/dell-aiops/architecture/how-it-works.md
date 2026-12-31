---
tags:
  - architecture
  - dell
description: "How Dell AIOps works: connectivity, the Collector, the proactive health score, analytics and data flow."
---
# Dell AIOps — How It Works

<div class="kb-summary">
How Dell AIOps works: connectivity, the Collector, the proactive health score, analytics and data flow.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
sys: "Your Dell systems"
col: "Collector (optional)\nVMware and SAN switches"
gw: "Secure connect gateway"
ai: "Dell AIOps\nscores, issues, forecasts"
por: "Portal"
out: "Email, webhooks,\nREST API"
sys -> gw
col -> gw
gw -> ai: "one path for all data"
ai -> por
ai -> out
```

Dell AIOps (formerly CloudIQ, for a time APEX AIOps) is Dell's cloud-based monitoring and analytics application for
Dell servers, storage, hyperconverged, data protection and network systems, with VMware integration. It is free for
systems with a valid ProSupport (or higher) contract and runs on Dell Private Cloud (4-hour disaster recovery SLO).
Source: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026).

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

A **gray number** means a connection problem, so the score is old. A **blue dash** means a new system without a score yet.
**A good score doesn't rule out a fault**, so read the alerts and health issues too.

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

The gateway is only a path for the data. If it stops, every system behind it goes out of date at once.

## How often data updates

| System | Performance | Capacity | Configuration |
|---|---|---|---|
| PowerMax/VMAX, PowerProtect DD, PowerScale, PowerFlex, Unity XT, XtremIO, SC Series | 5 minutes | 1 hour | 1 hour |
| PowerStore | 5 minutes | 5 minutes | 1 hour |
| PowerVault | 15 minutes | 1 hour | 1 hour |
| PowerEdge | 5 minutes | Not collected | 1 hour |
| PowerSwitch | 5 minutes | 1 hour | 1 hour |
| Connectrix, VMware | 5 minutes | 5 minutes | 5 minutes |
| VxRail | 5 minutes | 5 minutes | 24 hours |

VxRail collects every 5 minutes but **sends** its data every 30 minutes, 60 minutes or 24 hours, depending on its telemetry setting. Some PowerScale performance charts use 24-hour figures. Dell gives 5 minutes for alerts on Unity XT, and says other systems are similar.

## How long data is kept

Dell AIOps keeps up to **2 years** of history: 2 years of alerts, and 2 years of configuration data (hourly).

| Performance and capacity data | Every 5 minutes | Hourly | Daily |
|---|---|---|---|
| Whole system | 100 days | 2 years | 2 years |
| One object, such as a volume | 22 days | 90 days | 2 years |

**Export what you need for a performance problem early.** After 22 days, the 5-minute detail for a single volume is gone.

---

## See also

- [Ports](ports.md)
- [Design Standards](design-standards.md)
- [Deploy](../deploy/index.md)
