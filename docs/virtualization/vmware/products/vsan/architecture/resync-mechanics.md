---
tags:
  - architecture
  - vmware
  - vsan
  - vsphere-8
description: "Why vSAN copies data again, when it starts, where the new copy goes, how much space it needs, and how long it takes."
---
# vSAN — Resync Mechanics

<div class="kb-summary">
Why vSAN copies data again, when it starts, how much space it needs, and how long it takes.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

A **resync** is vSAN making the copies right again. The machines keep running meanwhile.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "A copy is missing"
q: "Did the disk\nreport an error?" {shape: diamond}
r: "Build a new\ncopy now"
w: "Wait 60 minutes"
b: "Is the host\nback?" {shape: diamond}
c: "Copy only\nthe changes"
a -> q
q -> r: "yes"
q -> w: "no"
w -> b
b -> c: "yes"
b -> r: "no"
```

## Why It Happens

| Cause | What vSAN does |
|---|---|
| A disk **breaks** (*degraded*) | Builds new copies **at once** |
| A host or disk is **gone** (*absent*) | Waits **60 minutes**, then builds new copies |
| A host **comes back** in time | Copies only what changed meanwhile |
| You change a **storage policy** | Writes the data in the new layout |
| You start **full data migration** | Moves all data off the host |
| Disks are filled **unevenly** | Moves data from full disks to emptier ones |
| You turn on **deduplication** or **encryption**, or some disk format upgrades | Empties and formats one disk group after the other |

More about the states: [Component States](component-states.md).

## Where the New Copy Goes

Two copies never share a host. With [fault domains](../operations/stretched-and-two-node.md#fault-domains-for-racks), they never share a rack.

So vSAN needs **one more host (or rack) than the policy's minimum** to repair itself. With RAID-1 and three hosts, there is no free place when one host is gone: the data stays readable, but with one copy less until the host is back.

## How Much Space It Needs

vSAN writes the new copy **before** it deletes the old one. No space means no repair. Keep about **30% free**.

vSAN works out its warning limits from your cluster. The **lower** of the two values counts ([KB 326889](https://knowledge.broadcom.com/external/article/326889)):

| Colour | Host rebuild reserve off | Host rebuild reserve on |
|---|---|---|
| Yellow | 70% full, or the host rebuild threshold | 70% full, or 80% of the host rebuild threshold |
| Red | 90% full, or the operations threshold | 90% full, or the host rebuild threshold |

See your numbers: Cluster → Monitor → vSAN → **Capacity**. How to react: [Check the space](../operations/procedures.md#check-the-space).

## How Long It Takes

There is no honest rule of thumb. It depends on the amount of data, the network, the disks and how busy the machines are. vSAN shows its own estimate: Cluster → Monitor → vSAN → **Resyncing Objects**.

Is it slower than you expect? Look at the **vSAN network** first, then at the disks.

## Should I Slow It Down?

**Normally not.** vSAN gives way to the machines by itself, and Broadcom recommends no manual limit ([KB 326963](https://knowledge.broadcom.com/external/article/326963)). An older version of this page suggested a limit during office hours. Don't do that: it makes the time with fewer copies **longer**, every day.

If a resync really hurts your machines: [how to set a limit, and remove it again](../operations/procedures.md#slow-down-a-resync).

## Evening Out the Disks

- Two disks differ by more than **30%**: vSAN moves data, when *Automatic Rebalance* is on
- A disk reaches **80%**: vSAN moves data in any case

Settings: [Spread the data over the new host](../operations/disks-and-hosts.md#spread-the-data-over-the-new-host). Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/monitor-the-vsan-cluster/about-vsan-cluster-rebalancing.html).

## Stretched Clusters

When a site is away, its copies are out of date. The machines run on the other site and the witness. When the site comes back, the changes must cross the link between the sites.

**Start all hosts of that site at about the same time**, best within 10 minutes. Otherwise vSAN may copy much more than it has to ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/introduction-to-stretched-clusters/vsan-stretched-cluster-best-practices.html)).

## See also

- [Procedures](../operations/procedures.md)
- [Component States](component-states.md)
- [How vSAN works](how-it-works.md)
- [vSAN capacity alarm](../../../topics/scenarios/vsan-capacity-alarm.md)
