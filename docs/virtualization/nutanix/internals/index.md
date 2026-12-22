---
tags:
  - nutanix
  - internals
description: "Nutanix internals: what each CVM service does, how metadata stays consistent, how the cluster rebuilds data, what Curator does in the background, and AHV scheduling."
---
# Nutanix — Internals

<div class="kb-summary">
A closer look at the services inside the Controller VM. Read [How It Works](../architecture/how-it-works/) first. You need this page for hard problems and design reviews, not for daily work.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## How the services depend on each other

```d2
direction: down

vm: "Guest VM I/O"
cvm: "Services on a CVM" {
  gen: "Genesis\nstarts the services"
  sg: "Stargate\nreads and writes"
  med: "Medusa\ninterface"
  cas: "Cassandra\nglobal metadata" {shape: cylinder}
  zeus: "Zeus\ninterface"
  zk: "ZooKeeper\nconfiguration" {shape: cylinder}
  cur: "Curator and Chronos\nbackground work"
  cer: "Cerebro\nsnapshots, replication"
}
disk: "Local disks" {shape: cylinder}

vm -> cvm.sg
cvm.sg -> disk
cvm.sg -> cvm.med: "where is the data?"
cvm.med -> cvm.cas
cvm.sg -> cvm.zeus: "which nodes, which disks?"
cvm.zeus -> cvm.zk
cvm.cur -> cvm.med: "scans metadata"
cvm.cur -> cvm.sg: "gives tasks"
cvm.cer -> cvm.sg
cvm.gen -> cvm.zk
```

| Service | Runs on | Has a leader? |
|---|---|---|
| Stargate | Every node | No |
| Cassandra (Medusa) | Every node | No, a majority decides |
| ZooKeeper (Zeus) | **Three nodes**, or five with redundancy factor 3 | Yes |
| Curator, Chronos | Every node | Yes, on the same node |
| Genesis | Every node | No |
| Acropolis | Every node | Yes |

When a leader stops, the others choose a new one by themselves. So a service "moves" to another CVM after a failure, and its most useful log is then on that CVM.

---

## Stargate: reads and writes

Stargate owns the disks of its node. The disk controllers are passed through to the CVM, so the hypervisor isn't in the path.

- **Writes** arrive at the local Stargate. It decides between the OpLog, for bursts of random writes, and the extent store, for sequential and sustained writes. It confirms the write only after the copies are on other nodes.
- **Reads** come from the cache in memory, then local disks, then another node.
- **Failure:** if a write to a disk hangs, Stargate marks the disk offline. If Stargate itself hangs, it stops on purpose and starts again. The hosts send their I/O to another CVM in the meantime.

That's why a `stargate.FATAL` file doesn't always mean data was at risk. Repeated ones do need a case.

---

## Metadata: global and local

| | Global metadata | Local metadata |
|---|---|---|
| Says | Which node has which piece of data | Where on this node's disks it is |
| Stored in | Cassandra, spread over all CVMs | A small database on each node |
| Copies | Three, or five with redundancy factor 3 | None needed. It belongs to that node's data |

Local metadata avoids a trip over the network for each lookup.

**Why three copies?** Every change needs the agreement of a **majority**, with the Paxos method. With three copies, one can be missing. This is also why two failed nodes at the same time are so serious with redundancy factor 2: some metadata then has no majority, and the cluster stops those I/Os to avoid wrong data.

**The ring:** the CVMs share the metadata among themselves in a ring. If a CVM or its metadata service is down for 30 minutes, the cluster takes it out of the ring and copies its part elsewhere, so a second failure doesn't hurt. Afterwards it has to be added again. See [Alerts and KB Articles](../troubleshooting/known-issues/).

```bash
# Read-only: every CVM should be Up and Normal
nodetool -h 0 ring
```

!!! danger "Never change the ring yourself"
    Don't use `nodetool` for anything but reading, and never delete files of Cassandra or ZooKeeper. That can destroy the whole cluster. Only Nutanix Support should do this.

---

## ZooKeeper: the configuration

It stores which nodes, disks, addresses and settings the cluster has, and helps services to choose their leaders. Its three copies are on different nodes, and on different blocks when possible. If one of these nodes fails for good, the cluster moves the role to another node.

---

## Curator: background work

Curator scans the metadata and gives work to all nodes. Chronos plans that work so it doesn't disturb the VMs.

- Rebuild missing copies after a failure
- Give back space after deletes
- Balance data over the disks and nodes
- Move cold data to slower disks
- Compress, deduplicate and erasure-code cold data
- Check stored data for errors

**When does it run?** A **full scan** about every six hours. Older versions also run a **partial scan** about every hour. From AOS 7.6, these regular partial scans are off ([KB-22741](https://portal.nutanix.com/kb/22741)). A failure starts a scan at once.

**In practice:** after you delete a lot of data, it can take several scans, plus up to 24 hours in the Recycle Bin, before the free space goes up. That's normal.

---

## How a rebuild works

1. A disk or node stops. Its data still has a copy elsewhere, so VMs continue.
2. Curator finds all data with too few copies.
3. **All** nodes copy a part of it, from many disks to many disks. So a larger cluster rebuilds faster.
4. Data Resiliency goes back to **OK**.

There's no spare disk. The cluster uses free space, which is why the [resilient capacity](../architecture/design-standards/) matters.

A CVM that is only stopped for maintenance doesn't lose its data. When it's back, it catches up with what changed.

---

## Acropolis and AHV

- The **Acropolis leader** plans VM tasks, gives out IP addresses in managed networks, and starts VMs again after a host fails.
- On each host, libvirt and QEMU run the VMs. Each VM is one QEMU process. Open vSwitch connects their network cards.
- The **Dynamic Scheduler (ADS)** moves VMs away from hosts that are too busy with CPU or storage, and follows your affinity rules. It reacts to shortages. It doesn't try to give every host exactly the same load.
- **AHV Turbo (Frodo)** gives each virtual disk several queues for I/O. That's one reason why several virtual disks are faster than one large one.

AOS keeps the real configuration of every VM. That's why changes with `virsh` disappear or cause trouble.

---

## Sources

- [Nutanix Cloud Bible: cluster components](https://www.nutanixbible.com/2f-book-of-basics-cluster-components.html)
- [AOS architecture](https://www.nutanixbible.com/4a-book-of-aos-architecture.html) and [data path](https://www.nutanixbible.com/4g-book-of-aos-data-io-path.html)
- [AHV architecture](https://www.nutanixbible.com/5a-book-of-ahv-architecture.html)
- [Metadata ring alert](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA00e000000CsclCAC)

## See also

- [Nutanix — How It Works](../architecture/how-it-works/)
- [Nutanix — Diagnostics](../troubleshooting/diagnostics/)
