---
tags:
  - san
  - operations
description: "See whether a SAN fabric is healthy in Nexus Dashboard: levels, slow ports, optics and SAN Insights, and how to confirm on the switch."
---
# Cisco Nexus Dashboard — Fabric Health

<div class="kb-summary">
How to see whether a fabric is healthy, and how to find a slow part.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "Fabric level is bad,\nor users say it's slow"
b: "Ports: errors, discards,\nbandwidth"
c: "Optical modules"
d: "SAN Insights: which\nhost and storage?"
e: "Confirm on the switch"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an Observer can look
- **Changes:** nothing here changes a setting, unless a step says so
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## Look at the Fabrics

**Manage > Fabrics** shows each fabric with two levels:

| Column | What it means |
|---|---|
| **Anomaly level** | Problems right now, such as a switch that's down |
| **Advisory level** | Cisco notices, such as security holes or old hardware |

**Compare fabric A with fabric B.** The same number of hosts and storage ports should be online in both. If one has fewer, some hosts have lost a path, and the next fault can stop them.

## Find a Slow Part

1. Open the fabric, and look at the ports with the most **errors** and **discards**
2. Look at the links between switches (ISLs). Are they busy?
3. Check the optical modules
4. With **SAN Insights**, find the host and storage with long completion times

Two terms in SAN Insights:

| Term | Meaning |
|---|---|
| **ECT** (exchange completion time) | How long a read or write took in total |
| **DAL** (data access latency) | How long the storage needed to send the first data |

**Compare them with a normal day.** If both went up, look at the **storage**. If only ECT went up, look at the **network and the host**. This is [Cisco's rule of thumb](https://gblogs.cisco.com/in/cisco-san-analytics-diaries-part-1-performance-metrics).

More: [SAN Insights](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/san-insights.html).

## Confirm on the Switch

Nexus Dashboard can be a few minutes behind. Check on the MDS:

```bash
show interface brief
show interface fc1/1 counters
show interface fc1/1 transceiver details
show logging log
```

Replace `fc1/1` with your port. These commands only read.

## If Data Is Missing

- Does the switch have a licence for SAN Insights?
- Is the time right on the switch **and** on the cluster?
- Is port 33000 open?
- Did the cluster reach its [limit](../architecture/design-standards.md#how-big)? 4.3.1 then shows a **Major** system anomaly

## Verify

- Both fabrics show the same number of devices
- Error counters don't grow any more
- The anomaly clears

## See also

- [Alerts](alerts.md)
- [Visibility](visibility.md)
- [Cisco MDS — Common Issues](../../mds/troubleshooting/common-issues.md)
