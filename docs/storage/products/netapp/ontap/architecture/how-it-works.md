---
tags:
  - architecture
  - netapp
description: "How ONTAP works: node pairs, how it writes, local tiers, storage VMs and volumes, snapshots, and copies to another site."
---
# NetApp ONTAP — How It Works

<div class="kb-summary">
How ONTAP works: node pairs, how it writes, local tiers, storage VMs and volumes, snapshots, and copies to another site.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

Two nodes always work as a pair. Each one looks after its own disks, and can take over those of its partner:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Servers and users"
s: "Storage VM:\nhas its own addresses"
a: "Node A, with\nits own disks"
b: "Node B, with\nits own disks"
c -> s
s -> a
a <-> b: "each keeps a copy of\nthe other's new writes"
```

## The Node Pair

- **A node fails:** its partner takes over its disks and addresses by itself. Servers wait for a short time, and then go on. Test this before you need it.
- **The node is back:** it gets its disks back by itself. By default, ONTAP waits **10 minutes** first.
- **Don't fill both nodes above half of their power.** One node must be able to carry all the work alone.

```bash
storage failover show
```

`Takeover Possible` should be `true` on every node. If it's `false`, fix that first, before any maintenance. Source: [takeover and giveback](https://docs.netapp.com/us-en/ontap/high-availability/ha_how_automatic_takeover_and_giveback_works.html).

**How big can it get?** Up to **24 nodes** (12 pairs) for files, and up to **12 nodes** when the cluster also has FC, iSCSI or NVMe over FC ([NetApp](https://docs.netapp.com/us-en/ontap/concepts/cluster-storage-concept.html)).

## How It Writes

1. A server writes. The node notes it in its **NVRAM**, a memory that survives a power cut.
2. The partner notes it too. **Only then does the server get its answer.**
3. At least every 10 seconds, the node writes everything to disk. This is a *consistency point*.

So nothing is lost when one node fails.

ONTAP **never overwrites** old blocks. It writes changes to a new place. That's why a snapshot takes no time and no space at first.

## From Disk to User

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
d: "Disks, in RAID groups"
l: "Local tier\n(older name: aggregate)"
v: "Volume"
n: "Files: shared folder\n(NFS, SMB)"
s: "Blocks: LUN\nor namespace"
d -> l
l -> v
v -> n
v -> s
```

| Part | What it means |
|---|---|
| Local tier | A pool of disks. Belongs to **one** node |
| Volume (FlexVol) | Lies in one local tier. You can move it to another one while it's in use |
| FlexGroup | One big folder that is spread over many volumes and nodes |
| Storage VM (SVM) | Like a small NetApp of its own: own addresses, volumes, users and rights |
| LIF | An address of a storage VM |

**LIFs for files** move to another port or node when theirs fails. **LIFs for LUNs normally stay where they are**, and the server uses another path. So a server needs paths to both nodes.

### RAID

| Kind | Disks that can fail at the same time in one group | Default for |
|---|---|---|
| RAID-DP | 2 | Flash and fast disks |
| RAID-TEC | 3 | Large, slow disks |

Source: [default RAID](https://docs.netapp.com/us-en/ontap/disks-aggregates/default-raid-policies-aggregates-concept.html).

## Protocols

| For | Protocols |
|---|---|
| Files | NFS 3, 4.0, 4.1 and 4.2, SMB 2 and 3 |
| Blocks | iSCSI, Fibre Channel, NVMe over FC, NVMe over TCP |
| Objects | S3 |

ASA systems only do blocks. Check [the ports](ports.md).

## Copies to Another Place

| Way | What you can lose | Goes over by itself? | Good for |
|---|---|---|---|
| SnapMirror, on a schedule | Everything since the last copy | No | Another city, backups with a longer history |
| SnapMirror synchronous, *Sync* | Nothing, **while it's in sync** | No | Important data, under 10 ms away |
| SnapMirror synchronous, *StrictSync* | Nothing. **If the other side is gone, the app gets errors** | No | Only when that's better than losing data |
| SnapMirror active sync | Nothing, while it's in sync | Yes, with a Mediator | Single apps, under 10 ms away |
| MetroCluster | Nothing | Only with a Mediator or Tiebreaker for the loss of a site | The whole system, at two sites |

- ***Sync* when the link breaks:** the app goes on, and only the first side gets the new data. ONTAP copies the rest by itself later. Until then, you **can** lose data ([NetApp](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-synchronous-disaster-recovery-basics-concept.html)).
- **Active sync** is for FC and iSCSI. NVMe came with 9.17.1, only for VMware. Files (NFS and SMB) came with 9.19.1 ([NetApp](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html)).
- **MetroCluster:** the change to the other site takes up to about 2 minutes. It isn't zero.

**Mediator or Tiebreaker?** Both run at a **third place** and see if a whole site is gone. The Mediator works with MetroCluster IP, and the Tiebreaker with IP and FC. Use only one of them. Without one, **you** must start the change after a site is lost ([NetApp](https://docs.netapp.com/us-en/ontap-metrocluster/install-ip/concept_considerations_mediator.html)).

## Snapshots and SnapCenter

A snapshot is on **the same disks** as the data. It helps against mistakes, but not when the system is lost. Copy it somewhere else with SnapMirror.

**SnapCenter** tells a database to hold still for a moment, makes the snapshot, and lets it go on. So the copy is clean for databases too. See [SnapCenter](../../snapcenter/index.md).

## See also

- [Design Standards](design-standards.md)
- [Integrations](integrations.md)
- [Health Checks](../operations/health-checks.md)
- [Common Issues](../troubleshooting/common-issues.md)
