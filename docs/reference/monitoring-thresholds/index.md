---
tags:
  - reference
  - monitoring
description: "Alert thresholds for VMware, ONTAP, Pure, Veeam, NSX and SAN, with vendor defaults and our own suggestions kept apart."
---
# Monitoring Thresholds

<div class="kb-summary">
When to warn, and when to wake someone. Vendor defaults and our own suggestions are marked.

*Applies to: vSphere, ONTAP, Pure FlashArray, Veeam, NSX and SAN*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
m: "A value is too high"
q: "Must someone act\nin the next hour?" {shape: diamond}
c: "Critical:\nwake someone"
w: "Warning:\nlook at it tomorrow"
m -> q
q -> c: "yes"
q -> w: "no"
```

**V** = default from the vendor. **S** = our suggestion for a start. Measure your own normal values for some weeks, and then change them.

## vSphere

| What | Warning | Critical | |
|---|---|---|---|
| Datastore used | 75% | 85% | V |
| CPU of a VM, for 5 minutes | 75% | 90% | V |
| CPU ready, **for each vCPU** | 5% | 10% | S |
| Host memory used | 80% | 90% | S |
| Ballooning or swapping | Any, for some minutes | Swapping that goes on | S |
| Disk latency | 20 ms | 30 ms | S |
| Host not connected | | Any | S |

### CPU ready: milliseconds or percent?

vCenter shows milliseconds, added up over the time of one point in the graph. In the *real-time* graph, one point is **20 seconds**:

**percent = milliseconds ÷ 200, and then ÷ the number of vCPUs**

A VM with 4 vCPUs and 4,000 ms has 20% in total, so **5% for each vCPU**. In graphs for a day or more, a point is longer, and the numbers are different.

## vSAN

| What | Warning | Critical | |
|---|---|---|---|
| Health | Yellow | Red | V |
| Free space | vSAN's own warning | vSAN's own error | V |
| Resync | Runs for hours | Objects with *reduced availability* that don't get better | S |

Use vSAN's own capacity page, because it knows how much it needs for repairs. A fixed "keep 30% free" is an old rule.

## ONTAP

| What | Warning | Critical | |
|---|---|---|---|
| Aggregate used, in ONTAP itself | 95% | 98% | V |
| Aggregate used, in Unified Manager 9.5 | 80% | 90% | V |
| Volume used | 80% | 90% | S |
| SnapMirror behind | 2 × the schedule | More than you may lose (RPO) | S |
| Broken drive, battery, fan or power | | Any | S |

**ONTAP itself warns very late.** Set your monitoring to 80% and 90%.

## Pure FlashArray

| What | Warning | Critical | |
|---|---|---|---|
| Space used | 80% | 90% | S |
| Latency | Twice your normal | Users notice it | S |
| Drive, controller or path | | Any fault | S |
| SafeMode turned off | | Any, **if you use it** | S |

## Veeam

| What | Warning | Critical | |
|---|---|---|---|
| Free space in the repository | 20% | 10% | S |
| Job | Warning | Failed twice in a row | S |
| Newest restore point | Older than planned | Older than you may lose (RPO) | S |
| Restore test | Not done this quarter | Failed | S |

A job that **didn't run** sends no error. So watch the age of the newest restore point, and not only the errors.

## Network, NSX and SAN

| What | Warning | Critical | |
|---|---|---|---|
| Uplink or link between switches | 60% | 80% | S |
| Lost packets | 0.1% | 1% | S |
| BGP neighbour | | Not *Established* | S |
| Host or Edge tunnel | Some down | All down | S |
| SAN errors (CRC) | **Still growing** | Growing quickly | S |

With two links that share the load, 60% on each is already too much. **One alone can't carry 120%.**

## Good alerts

- Every alert has an owner and a next step. If nobody has to do anything, delete it
- Use an average over some minutes, and not single peaks
- Test it: does the message really reach the person at night?
- Monitor the monitoring

Sources: [CPU ready](https://knowledge.broadcom.com/external/article/306576/converting-between-cpu-summation-and-cpu.html),
[datastore alarm](https://knowledge.broadcom.com/external/article/450627/datastore-usage-on-disk-alarm-behavior-a.html),
[VM CPU alarm](https://knowledge.broadcom.com/external/article?articleNumber=319458),
[ONTAP](https://docs.netapp.com/us-en/ontap/volumes/aggregate-fullness-overallocation-alerts-concept.html),
[Unified Manager](https://docs.netapp.com/us-en/oncommand-unified-manager-95/online-help/reference-aggregate-thresholds-page.html).

## See also

- [Capacity Planning](../capacity-planning/index.md)
- [Incident Response](../incident-response/index.md)
