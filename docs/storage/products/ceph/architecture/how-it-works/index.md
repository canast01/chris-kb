---
tags:
  - architecture
  - ceph
description: "How Ceph works: where it puts data, what each service does, what happens when a disk or a monitor fails, and the two kinds of pools."
---
# Ceph — How It Works

<div class="kb-summary">
How Ceph works: where it puts data, what each service does, what happens when a disk or a monitor fails, and the two kinds of pools.

*Applies to: Red Hat Ceph Storage · Upstream Ceph*
</div>

Ceph joins the disks of many servers into one storage. The client works out **by itself** where data belongs, so there is no central part to wait for:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Client has the map\nof the cluster"
g: "Object belongs to a\nplacement group (PG)"
r: "CRUSH rule: PG belongs\nto these 3 disks"
p: "First OSD"
o: "Two more OSDs"
c -> g
g -> r
r -> p: "client writes"
p <-> o: "copy, then\nconfirm"
```

The client gets its answer **when all copies are stored**.

## The Services

| Service | What it does | How many | If one fails |
|---|---|---|---|
| OSD | Looks after one disk | One for each disk | Ceph makes the missing copies again by itself |
| MON | Keeps the map of the cluster | 3, or better 5 in large ones | No problem, while **more than half** still run |
| MGR | Dashboard, metrics, automatic tasks | 2 | The other one takes over |
| MDS | File names and folders, only for CephFS | 2 or more | Short pause for CephFS |
| RGW | Object storage (S3) | 2 or more, behind a load balancer | The others go on |

**If half of the MONs or more are gone, treat it as a full outage.** Running clients may go on for a while with their old map, but new ones can't connect, and Ceph can't react to any more failures. Bring the MONs back first. Source: [Monitors](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-mons/).

```bash
ceph status
ceph health detail
```

Also keep the clocks equal on all servers. Ceph warns when they differ by more than 0.05 seconds.

## When a Disk or Server Fails

1. The OSDs check each other about every **6 seconds**.
2. No answer for **20 seconds**: the OSD is marked **down**. Data is still there, with one copy less.
3. After **10 minutes**, it's marked **out**. Ceph now makes the missing copies on other disks.

**For planned work, tell Ceph to wait.** Otherwise it starts to copy a lot of data for nothing:

```bash
ceph osd set noout
# do the work on ONE server, and wait until it's back
ceph osd unset noout
```

**Don't forget the last line.** With `noout` on, Ceph doesn't repair anything by itself.

### How Fast It Repairs

Since Quincy, a *profile* decides this. The old settings `osd_max_backfills` and `osd_recovery_max_active` have no effect, unless you allow them on purpose. To repair faster, and slow your users a bit:

```bash
ceph config set osd osd_mclock_profile high_recovery_ops
# afterwards, go back to the default
ceph config rm osd osd_mclock_profile
```

Source: [mClock](https://docs.ceph.com/en/latest/rados/configuration/mclock-config-ref/).

## What the PG States Mean

| State | What it means | What to do |
|---|---|---|
| `active+clean` | All good | Nothing |
| `degraded`, `undersized` | Copies are missing. Data can still be used | See which OSD is down |
| `recovering`, `backfilling` | Ceph is copying | Wait. Don't change more |
| `remapped` | Data is moving to other disks | Wait |
| `peering` | The OSDs are agreeing on what's newest | Normal for seconds. If it stays, check the OSDs |
| `peered`, not `active` | **Too few copies. Clients must wait** | Bring OSDs back |
| `stale` | The MONs hear nothing about it | Check the servers of these OSDs |
| `down`, `incomplete` | **Data that's needed is on a failed OSD** | **Don't delete any OSD.** Bring the failed ones back, and get help |

Source: [PG states](https://docs.ceph.com/en/latest/rados/operations/pg-states/).

## Where Copies Go: CRUSH

CRUSH is a set of rules. The most important one: **put each copy on a different server**. In a large cluster, use different *racks* instead.

- A bigger disk gets more data. Its *weight* is its size in TiB. So a "4 TB" disk has about 3.6.
- Every change to the rules or weights **moves data**. Plan it, and do one thing at a time.

See the tree with servers and disks:

```bash
ceph osd tree
```

Editing the map by hand is rarely needed and can move everything. Read [Ceph's guide](https://docs.ceph.com/en/latest/rados/operations/crush-map-edits/) first.

## Two Kinds of Pools

| | Copies (*replicated*, 3) | Parity (*erasure coded*, 4+2) |
|---|---|---|
| 100 GB of data takes | 300 GB | 150 GB |
| Servers you need at least | 3 | 6, better 7 |
| Disks or servers that can fail without losing data | 2 | 2 |
| Small writes | Fast | Slower |
| Good for | Virtual machines, databases | Backups, archives, object storage |

- **Never set copies to 2, or `min_size` to 1.** One more failure can then lose data.
- **Virtual disks or CephFS on a parity pool** need `allow_ec_overwrites`. You **can't turn it off again**. They also need a normal pool for their metadata ([Ceph](https://docs.ceph.com/en/latest/rados/operations/erasure-code/)).

## Inside an OSD: BlueStore

| Part | What it holds | Put it on |
|---|---|---|
| Data | The objects | The main disk |
| DB | Where everything is | With slow disks: on an SSD or NVMe |
| WAL | The newest changes | With the DB. It needs no place of its own |

With slow disks, give the DB at least **2.5%** of the size of the data disk. Before Squid, 4% for object storage ([Ceph](https://docs.ceph.com/en/latest/rados/configuration/bluestore-config-ref/)). With only SSDs, keep everything together.

**Several OSDs often share one NVMe for their DB. If it fails, all of them are lost.** So don't put too many on one.

## See also

- [Design Standards](../design-standards/index.md)
- [Deploy](../../deploy/index.md)
- [Integrations](../integrations/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
