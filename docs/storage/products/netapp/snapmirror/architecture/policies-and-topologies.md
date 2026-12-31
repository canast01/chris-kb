---
tags:
  - netapp
  - architecture
description: "SnapMirror policies, rules and labels: what is copied, how long it is kept, and how to build fan-out, cascade and fan-in layouts."
---
# SnapMirror — Policies and Layouts

<div class="kb-summary">
How a policy decides what is copied and kept, and how to use more than one copy.

*Applies to: ONTAP 9.20.1 · Older releases where a line says so*
</div>

```d2
direction: right
a: "Source"
b: "Copy 1\nfor disasters"
c: "Copy 2\nfor old versions"
d: "Copy 3\nthe last one"
a -> b: "fan-out"
a -> c: "fan-out"
c -> d: "cascade"
```

!!! note "What was checked"
    The facts come from NetApp's ONTAP 9 guides, read in December 2026. **Nothing was run on a real cluster.** Each section links to its source. Try everything on test clusters first.

## The Policy Decides

The **schedule** decides *when* SnapMirror copies. The **policy** decides *what* it copies, and how many snapshots stay on the copy.

| Policy type | Use it for |
|---|---|
| `async-mirror` | Disaster recovery: the copy looks like the source |
| `vault` | Old versions: selected snapshots, kept longer |
| `mirror-vault` | Both on one copy. NetApp calls it *unified replication* |
| `sync-mirror` | No data loss while in sync. If the copy fails, clients keep working |
| `strict-sync-mirror` | No data loss. **If the copy fails, clients stop** |
| `continuous` | S3 buckets only |

Source: [Custom policies](https://docs.netapp.com/us-en/ontap/data-protection/create-custom-replication-policy-concept.html), [Policy for buckets](https://docs.netapp.com/us-en/ontap/s3-snapmirror/index.html)

## Ready-Made Policies

| Policy | What it copies |
|---|---|
| **MirrorAllSnapshots** | All snapshots, and the newest data |
| **MirrorLatest** | Only the newest data |
| **MirrorAndVault** | The newest data, with 7 daily and 52 weekly snapshots |
| **Unified7year** | The same, with 84 monthly snapshots |
| **XDPDefault** | Daily and weekly snapshots, for a vault |
| **Asynchronous** | The newest data, daily and weekly snapshots, with a schedule of one hour |
| **Sync**, **StrictSync** | Synchronous copies |
| **AutomatedFailOver**, **AutomatedFailOverDuplex** | [Active sync](../operations/active-sync.md) |
| **Continuous** | [S3 buckets](../operations/object-storage.md) |

The full list is in NetApp's guide. Source: [Default policies](https://docs.netapp.com/us-en/ontap/data-protection/default-protection-policies-concept.html), [Unified replication](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-unified-replication-concept.html)

## Labels: Why a Snapshot Isn't Copied

A vault copies a snapshot only if two labels are **the same**:

1. The snapshot policy on the **source** gives the snapshot a label, such as `weekly`
2. The SnapMirror policy has a rule for `weekly`, with a number to keep

**No label, or another spelling: the snapshot isn't copied.** The relationship still looks healthy. So check the snapshots on the copy, not only the status.

Add a rule on the destination cluster:

```bash
snapmirror policy add-rule -vserver svm1_dr -policy my_vault -snapmirror-label bi-weekly -keep 26
snapmirror policy show -policy my_vault -instance
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/define-rule-policy-task.html
```

The type `async-mirror` doesn't take extra rules. Source: [Rules](https://docs.netapp.com/us-en/ontap/data-protection/define-rule-policy-task.html)

## One Copy for Both Jobs?

**Unified replication** needs less space, and less network traffic.

**Use two copies instead** when the data changes a lot. NetApp gives an example: a volume with hourly snapshots of database logs fits better with a normal mirror.

**Good to know:** the first transfer doesn't bring the old snapshots of the source. The history starts on that day.

Source: [Unified replication](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-unified-replication-concept.html)

## Snapshots Made on the Copy

A rule can have a **schedule** of its own. Then the destination makes its own snapshots. NetApp calls them *long-term retention snapshots*. They stay, even when the source deletes its snapshot.

- FlexVol volumes only, not FlexGroup
- In a cascade, **only on the last copy**. On a middle copy, backups go missing. Newer releases block it

Source: [Long-term retention](https://docs.netapp.com/us-en/ontap/data-protection/long-term-retention-snapshots-concept.html), [Copies on the destination](https://docs.netapp.com/us-en/ontap/data-protection/define-schedule-create-local-copy-destination-task.html)

## More Than One Copy

| Layout | Picture | Use it for |
|---|---|---|
| **Fan-out** | One source, several copies | One copy for disasters, one for old versions |
| **Cascade** | Source, copy, copy of the copy | A third site, without more load on the source |
| **Fan-in** | Several sources, one cluster for copies | Branch offices. Each needs its own volume |

**Limits:**

| Type | Fan-out | Cascade |
|---|---|---|
| **Asynchronous** | Any mix of mirror and vault | Any mix |
| **Synchronous** | One synchronous copy. The others must be asynchronous | From 9.6. The second step must be asynchronous |
| **Active sync** | One asynchronous copy more | **Not supported** |
| **Storage VM recovery** | Two copies at most, from 9.4 | Check with NetApp |

**After a problem,** these layouts need longer to resync. The status can say *preparing* for a long time. That's normal.

If the middle copy of a cascade is lost, you can connect the first and the last one. A new full transfer isn't needed.

Source: [Fan-out and cascade](https://docs.netapp.com/us-en/ontap/data-protection/supported-deployment-config-concept.html), [Active sync](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/architecture-concept.html), [Storage VM](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-svm-replication-concept.html)

## Synchronous or Not?

| | Asynchronous | Synchronous |
|---|---|---|
| **You can lose** | Everything since the last transfer | Nothing, while it's *InSync* |
| **Distance** | Any | Latency of 10 ms at most |
| **Copies for each HA pair, 9.20.1** | See NetApp's *Hardware Universe* | AFF 600, ASA 400, FAS 80, ONTAP Select 40 |

You can change from one to the other without a new full transfer. **Changing the policy isn't enough:** you delete the relationship, make a new one, and resync. Follow NetApp's steps, because the common snapshots must stay.

Source: [Synchronous](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-synchronous-disaster-recovery-basics-concept.html), [Change the type](https://docs.netapp.com/us-en/ontap/data-protection/convert-type-snapmirror-task.html)

## Licenses

| You want | You need |
|---|---|
| Mirror and vault | *SnapMirror*, on both clusters |
| Synchronous, active sync | Also *SnapMirror synchronous*, on both clusters |
| Copies to object storage | Also *SnapMirror cloud*. See [Cloud and S3](../operations/object-storage.md) |

The first two are part of *ONTAP One*. Source: [Licenses](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-licensing-concept.html)

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Exam Map](../learning-path/exam-map.md)
