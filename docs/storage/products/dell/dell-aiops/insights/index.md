---
tags:
  - dell
description: "Dell AIOps: Workload Insights, Performance Predictions, and Bottleneck Detection reference covering Performance Predictions, Bottleneck Detection, Noisy..."
---
# Dell AIOps: Workload Insights, Performance Predictions, and Bottleneck Detection

<div class="kb-summary">
Dell AIOps: Workload Insights, Performance Predictions, and Bottleneck Detection.
*Applies to: Dell AIOps*
</div>

```d2
direction: right

what_dell_aiops_finds: "What Dell AIOps finds" {shape: rectangle}
where_to_look: "Where to look" {shape: rectangle}
common_bottlenecks: "Common bottlenecks" {shape: rectangle}
common_issues: "Common issues" {shape: rectangle}

what_dell_aiops_finds -> where_to_look
where_to_look -> common_bottlenecks
common_bottlenecks -> common_issues
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). The "noisy neighbour" API call and
its output that were here weren't in any Dell document used for this page; the REST API is read-only and its
endpoints are in Dell's API reference. They were removed.

## What Dell AIOps finds

| Feature | What it does | Supported on |
|---|---|---|
| Performance anomaly detection | Compares current performance with history and flags values outside the normal range | All storage platforms, networking devices, PowerEdge servers |
| Performance impact detection | Checks whether a latency increase comes from a change in the workload or from competing resources, and names the storage objects most likely causing the contention | PowerMax/VMAX, PowerStore, VxRail, Unity XT, PowerScale, PowerFlex |
| Capacity full prediction | Daily analysis; predicts, within a quarter, when capacity will be full | Pools, clusters, file systems, appliances, subscriptions |
| Capacity anomaly detection | Hourly analysis; flags a sudden surge in capacity use, for example a runaway query | Storage |
| Reclaimable storage | Lists storage that can be reclaimed (**Optimize** menu) | Storage |

Workload contention is what this site used to call a "noisy neighbour": one workload using shared resources and
slowing others. Dell AIOps reports it as a performance impact with the likely storage objects.

## Where to look

- **Home:** the Capacity Approaching Full tile and system performance impacts
- **Monitor > Infrastructure:** choose **Performance** in the drop-down; open a system to see its performance charts
  and anomalies
- **Optimize:** Reclaimable Storage and related knowledge base articles

## Common bottlenecks

General storage guidance (not from Dell AIOps) for what an impact often points to:

| Bottleneck | Usual cause | Typical fix |
|---|---|---|
| Front-end bandwidth saturated | Host-facing port congestion | Add front-end ports or faster links |
| Controller CPU busy | Too much work on one controller or node | Rebalance volumes or workloads |
| Back-end bandwidth saturated | Drive or enclosure limits | Spread volumes across more drives or enclosures |

## Common issues

| Issue | Likely cause | Fix |
|---|---|---|
| No health score or charts for a new system | Recently added (blue dash) | Wait for its first data; check connectivity if it stays empty |
| Performance impact not shown | System type not supported for impact detection | Use the system's own tools; anomaly detection still applies |
| Scheduled job shows as an anomaly | A regular job changes the pattern | Check the time against your job schedule and record it in the ticket |
