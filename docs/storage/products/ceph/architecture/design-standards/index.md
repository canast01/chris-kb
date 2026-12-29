---
tags:
  - architecture
  - ceph
description: "Plan a Ceph cluster: number of servers, hardware, copies or erasure coding, failure domains, placement groups, network and free space."
---
# Ceph — Design Standards

<div class="kb-summary">
How many servers, disks and copies do you need, and how much space must stay free?

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

q: "What do you store?" {shape: diamond}
r: "3 copies\n(replicated)"
e: "Erasure coding\nfor example 4+2"
h: "At least 3 servers.\n4 is better"
k: "At least 6 servers.\n7 is better"

q -> r: "VM disks,\ndatabases"
q -> e: "backups,\nlarge files"
r -> h
e -> k
```

## Number of servers

Ceph spreads the copies over **different servers**. If a server fails, Ceph makes new copies on the others. That only works if there is another server left.

| Method | You need | Better | 1 TB of data uses |
|---|---|---|---|
| 3 copies | 3 servers | 4 | 3 TB |
| Erasure coding 4+2 | 6 servers | 7 | 1.5 TB |
| Erasure coding 8+3 | 11 servers | 12 | 1.4 TB |

Ceph advises [one server more than the minimum](https://docs.ceph.com/en/latest/rados/operations/erasure-code/) for erasure coding. **Many small servers are safer than a few very large ones**, because less data has to move when one fails.

**Never use 1 copy. Avoid 2 copies.** With 2, one failure during maintenance can lose data.

## Hardware

These are Ceph's [minimums](https://docs.ceph.com/en/latest/start/minimum-hardware/) and [advice](https://docs.ceph.com/en/latest/start/hardware-cpu-memory/). An OSD is the program that looks after one disk.

| Part | CPU | Memory |
|---|---|---|
| OSD on a hard disk | 1 thread, better 3 | At least 4 GB. 6 GB helps |
| OSD on NVMe | 4 threads, better 6 | At least 4 GB |
| Monitor and manager server | 2 cores | 32 GB for a very small cluster, 64 GB for up to about 300 OSDs, 128 GB above that |
| MDS (for CephFS) | 2 fast cores | At least 8 GB |

- Buy more memory than the sum. Ceph advises **twice** the number of OSDs × 4 GB
- Give the operating system its own disk, preferably mirrored
- Use **SSDs for the monitors**
- Use SSDs for data centers, not for desktops
- With hard disks, put the metadata (WAL and DB) on an SSD: [at most 5 hard disks per SATA or SAS SSD, or 15 per fast NVMe](https://docs.ceph.com/en/latest/start/hardware-storage-devices/). If that SSD fails, **all OSDs that use it fail too**

**Monitors:** use 3, or 5 for a larger cluster, each on another server. More than half must be up, or the whole cluster stops. **Managers:** use 2.

## Copies or erasure coding

| | 3 copies | Erasure coding |
|---|---|---|
| Speed for small writes | Better | Slower |
| Space | Uses a lot | Uses much less |
| VM disks (RBD) and CephFS | Yes | [Yes, for the data only](https://docs.ceph.com/en/latest/rados/operations/erasure-code/). The metadata needs a pool with copies |

To use an erasure-coded pool for RBD or CephFS, turn this on:

```bash
ceph osd pool set <ec-pool> allow_ec_overwrites true
```

!!! danger "Squid (19.2): data could be damaged in erasure-coded pools"
    [Version 19.2.9](https://docs.ceph.com/en/latest/releases/squid/) fixes a bug that could damage data when one request both writes and truncates. If you still use Squid with erasure coding, update soon, then plan the move to a newer release. **19.2.9 is the last Squid version.**

## Which disks and which servers (CRUSH rules)

A rule says over **what** Ceph spreads the copies (servers, racks) and on **which kind** of disk. You don't need a separate tree for SSDs: Ceph [knows the kind of each disk](https://docs.ceph.com/en/latest/rados/operations/crush-map/).

```bash
# Look first
ceph osd crush tree
ceph osd crush class ls

# name, root, spread over, kind of disk
ceph osd crush rule create-replicated ssd-by-host default host ssd
ceph osd crush rule create-replicated by-rack default rack
```

Spread over racks only if you have **at least as many racks as copies**, and the racks are in the CRUSH tree. Otherwise Ceph can't place all copies.

!!! warning "Changing the rule of a pool moves its data"
    `ceph osd pool set <pool> crush_rule <rule>` can move most of the pool. Check the free space, and plan it for a quiet time.

## Placement groups (PGs)

Ceph divides each pool into PGs. **Let the autoscaler choose the number.**

```bash
ceph osd pool autoscale-status
ceph osd pool set <pool> pg_autoscale_mode on
```

For a large pool, tell Ceph at the start that it will be large. That avoids moving data later:

```bash
ceph osd pool set <pool> bulk true
```

Ceph's default goal is 100 PGs per OSD. Its guide [recommends 200](https://docs.ceph.com/en/latest/rados/operations/placement-groups/) for all but the smallest clusters. Changing it moves data.

## Network

- At least [10 Gb/s, and 25 Gb/s for a busy cluster](https://docs.ceph.com/en/latest/start/hardware-networks/)
- Connect each server to two switches
- A second network for traffic between the OSDs is [optional](https://docs.ceph.com/en/latest/rados/configuration/network-config-ref/). **If you have one, both networks must work**: an OSD that can't be reached on one of them is reported as down
- Use large packets (MTU 9000) only if **every** device on the path supports it

| To copy again after a failure | 1 Gb/s | 10 Gb/s |
|---|---|---|
| 1 TB | 3 hours | 20 minutes |
| 10 TB | 30 hours | 3 hours |

## Free space

| OSD is this full | What happens |
|---|---|
| 85% | Warning (nearfull) |
| 90% | Ceph moves no more data to it (backfillfull) |
| 95% | **Writing stops** (full) |

**Plan for a failed server.** With 4 equal servers, the other 3 must hold everything. If you want to stay below 85% then, don't fill the cluster above about **63%** (85% × 3 ÷ 4).

```bash
ceph df
ceph osd df tree
ceph osd dump | grep ratio
```

To get an earlier warning, change it with the [`ceph osd set-nearfull-ratio`](https://docs.ceph.com/en/latest/rados/operations/health-checks/) command. **An older version of this page changed the wrong settings**, which do nothing on a cluster that already exists.

## See also

- [How It Works](../how-it-works/index.md)
- [Deploy](../../deploy/index.md)
- [Ports](../ports.md)
