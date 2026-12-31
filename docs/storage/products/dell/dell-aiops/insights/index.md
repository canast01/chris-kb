---
tags:
  - dell
description: "What Dell AIOps finds by itself: performance anomalies, competing workloads and capacity predictions, and where to look."
---
# Dell AIOps: Workload Insights, Performance Predictions, and Bottleneck Detection

<div class="kb-summary">
What Dell AIOps finds by itself: anomalies, competing workloads and capacity predictions.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
n: "New data from a system"
h: "Compare with its own history"
p: "Performance anomaly"
i: "Performance impact"
c: "Capacity surge"
f: "Date when it will be full"
w: "Names the objects that compete"
n -> h
h -> p: "outside the normal range"
h -> c: "every hour"
h -> f: "every day"
p -> i: "latency goes up"
i -> w
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026). The "noisy neighbour" API call and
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

## Capacity

The **Capacity Approaching Full** tile on the Home page shows when storage is expected to run out of space:

| Label | Meaning |
|---|---|
| **Imminent** | Expected to run out within 24 hours |
| **Full** | Full now |
| **Within a week, month or quarter** | Expected to be full in that time |

- It covers pools, clusters, file systems, appliances and subscriptions. Select one to see its trend and forecast
- **Imminent** works for Unity XT, PowerFlex, PowerVault ME, PowerMax/VMAX, PowerStore, PowerScale and VxRail
- **You can't set your own capacity limits here.** Capacity problems show up as health issues, so people who subscribe to those emails hear about them
- If your team wants its own limits, for example act at 70% used and treat 85% as urgent, write them down as team policy and set alerts **on the storage system**

| Problem | Likely cause | What to do |
|---|---|---|
| The forecast looks wrong | A big one-off change, such as a migration, bends the trend | Look at a longer period, and leave time for the trend to settle |
| Used space doesn't match the system's own page | The two pages may count data reduction, snapshots or logical space differently | Compare the same measure on both |
| A new pool isn't shown | Its data hasn't arrived yet. Capacity updates every hour on most systems | Wait, then check the Last Contact Time |
| There's no forecast | Not known | **Don't read it as "plenty of space".** Check the system itself |

The likely causes in this table are general storage experience, not from Dell's paper.

## Check a performance anomaly

1. Go to **Monitor > Infrastructure**, choose **Performance**, and open the system
2. Look at the marked anomaly: which figure moved (latency, IOPS or bandwidth), and when it started
3. Compare the start time with your change records and scheduled jobs
4. If nothing explains it, look at the busiest volumes and hosts. Open a Dell case if you still can't tell
5. Write down what you found. **5-minute detail for a single volume is kept for only 22 days**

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
