---
tags:
  - nutanix
  - architecture
  - design
description: "Nutanix design rules with sources: fault tolerance and node counts, replication factor, erasure coding, Controller VM size, containers, free space, networking and upgrade order."
---
# Nutanix — Design Standards

<div class="kb-summary">
The rules that decide how many nodes you need, how much of the storage you can really use, how to set up containers and networks, and in which order to upgrade.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

- **Sizing:** use [Nutanix Sizer](https://sizer.nutanix.com) for the real numbers. This page explains the rules behind them.
- **Compatibility:** check hardware, hypervisor and AOS versions in the [compatibility matrix](https://portal.nutanix.com/page/documents/compatibility-interoperability-matrix).
- **Version:** choose an AOS release that is still in maintenance. See [Release Notes](../../release-notes/).

---

## Choose the fault tolerance first

This decides the number of nodes and most of the usable capacity.

```d2
direction: down

q1: "Must the cluster survive\ntwo nodes failing at once?" {shape: diamond}
q2: "More than 16 nodes?" {shape: diamond}
q3: "Must it survive a node\nplus a disk elsewhere?" {shape: diamond}
rf2: "Replication factor 2 (1N/1D)\n3 nodes or more"
rf3a: "Replication factor 3 (1N&1D)\n3 nodes or more"
rf3b: "Replication factor 3 (2N/2D)\n5 nodes or more"

q1 -> rf3b: "yes"
q1 -> q2: "no"
q2 -> rf3b: "yes, recommended"
q2 -> q3: "no"
q3 -> rf3a: "yes"
q3 -> rf2: "no"
```

| Setting in Prism | Survives | Copies | Minimum nodes |
|---|---|---|---|
| **1N/1D** | One node **or** one disk | 2 | 3 |
| **1N&1D** | One node **and** one disk on another node | 3 | 3 |
| **1N/2D** | One node **or** two disks on different nodes | 3 | 5 |
| **2N/2D** | Two nodes **or** two disks | 3 | 5 |

- Nutanix recommends replication factor 3 for clusters with more than 16 nodes.
- Replication factor 1 keeps a single copy. Use it only for software that protects its own data, and read Nutanix KB-11291 first.
- One- and two-node clusters exist for small remote sites. They have their own limits, such as no cluster expansion for a single node.

### Block and rack awareness

A **block** is one chassis, which can hold several nodes. With awareness, AOS keeps the copies in different blocks or racks.

| | Blocks or racks needed for 2 copies | Blocks or racks needed for 3 copies (2N/2D) |
|---|---|---|
| Block awareness | 3 | 5 |
| Rack awareness | 3 | 5 |

Block awareness works automatically when there are enough blocks and enough free space, but it's best effort. Rack awareness needs you to define the racks in Prism first. Check the current state in Prism Element under **Data Resiliency Status**, or run:

```bash
ncli cluster get-domain-fault-tolerance-status type=node
ncli cluster get-domain-fault-tolerance-status type=rackable_unit
```

---

## Free space: the number that matters

| Limit | What happens above it |
|---|---|
| **Resilient capacity** | The cluster can no longer rebuild all data after a node fails. Data resiliency turns **Critical** |
| **95%** of the pool or a container | The cluster goes **read-only**, and VMs stop working |

For replication factor 2, Nutanix gives this rule for the most you should use:

```text
maximum use = 0.9 x (total capacity - capacity of the largest node)
```

**Example:** four nodes with 20 TB each. 0.9 x (80 - 20) = 54 TB of raw space, including both copies. That is about 27 TB of VM data before compression.

Plan the next purchase well before that point. Buying and adding a node takes weeks, and deleting data doesn't free space at once.

---

## Storage containers

Start with **one** container. More containers don't add performance, and free space is shared anyway. Create another only when you need a different setting.

| Setting | Recommendation | Reason |
|---|---|---|
| Compression | On, with delay 0. This is the default for new containers | Helps almost every workload. It gains nothing on data that is already compressed or encrypted |
| Deduplication | Off, except for full-clone or persistent desktops and physical-to-virtual migrations | Little gain for servers and linked clones |
| Erasure coding | On for backups, archives, file and log servers. Off for desktops and write-heavy workloads | Overwrites make AOS recalculate parity |
| Advertised capacity | Set it to keep one node (two copies) or two nodes (three copies) of space free | Stops hypervisors from filling the space needed for a rebuild |

### Erasure coding (EC-X)

Erasure coding works on data that hasn't been overwritten for more than seven days. AOS chooses the strip size from the number of nodes:

| Nodes | Strip for one failure | Overhead | Strip for two failures | Overhead |
|---|---|---|---|---|
| 4 | 2 data + 1 parity | 1.5x | Not available | — |
| 5 | 3 + 1 | 1.33x | Not available | — |
| 6 | 4 + 1 | 1.25x | 2 + 2 | 2x |
| 7 | 4 + 1 | 1.25x | 3 + 2 | 1.6x |
| 8 or more | 4 + 1 | 1.25x | 4 + 2 | 1.5x |

For comparison, two full copies cost 2x and three copies cost 3x. Nutanix recommends at least one node more than the strip size for one failure, and two more for two failures, so that there's room to rebuild.

---

## Controller VM size

Each node gives part of its CPU and memory to its CVM. Foundation sets the size when it images the node.

| Node | Logical cores | Memory |
|---|---|---|
| Recommended for full flexibility | 14 | 64 GiB |
| Minimum, all-flash up to 48 TB | 8 | 32 GiB |
| Minimum, hybrid up to 44 TB | 8 | 28 GiB |
| Dense nodes above 92 TB | 12 to 14 | 40 to 64 GiB |
| Small remote site, one socket | 6 | 20 GiB |

Replication factor 3 needs more memory. Check the [current table](https://portal.nutanix.com/page/documents/details?targetId=Advanced-Admin-AOS:app-nutanix-cloud-infra-cvm-field-specifications-c.html) for your node type. Change the CVM's CPU settings only when Nutanix Support tells you to.

---

## Compute sizing

- Size the cluster so that all important VMs still run with one node down, or two for 2N/2D.
- Subtract the CVM on every node before you count the space for VMs.
- On AHV production clusters, turn on guaranteed restarts: **Prism Element → Settings → Manage VM High Availability → Enable HA Reservation**. AHV then keeps memory free for a failed host. Without it, restarts are best effort, and some VMs may stay off.
- Keep the default reservation type. The older host-based type is no longer supported.

---

## Network

```d2
direction: right

tor1: "Switch A"
tor2: "Switch B"
host: "AHV host" {
  bond: "Bond of two ports\n10 Gbps or faster"
  br0: "Bridge br0"
  mgmt: "Host and CVM\nuntagged VLAN"
  vms: "Guest VMs\ntagged VLANs"
  bond -> br0
  br0 -> mgmt
  br0 -> vms
}
bmc: "Management port\n(IPMI, iDRAC, iLO)"
oob: "Out-of-band network"

tor1 -> host.bond
tor2 -> host.bond
oob -> bmc
```

| Topic | Rule |
|---|---|
| Links | At least two ports of 10 Gbps or faster, to two switches |
| Load balancing | **active-backup** is the default and the recommendation. Use LACP with balance-tcp only if you need more throughput and the switches are set up for it |
| VLANs | Hosts and CVMs in the untagged VLAN, guest VMs in tagged VLANs |
| **MTU** | **Leave the CVM at 1,500. Nutanix doesn't support a higher value there** |
| Jumbo frames | Only on hosts and guest VMs that need them, and then on every switch port in the path. Overlay networks (VPCs) need at least 1,600 |
| Separate storage VLAN | Optional. Nutanix advises it only when security rules require it |
| Firewalls | Never between the CVMs and hosts of one cluster |

### Addresses to reserve

| Address | How many |
|---|---|
| Host | One per node |
| CVM | One per node, in the same subnet as the hosts |
| Management port (IPMI, iDRAC, iLO) | One per node |
| Cluster virtual IP | One per cluster |
| Data services IP, for Volumes and some services | One per cluster |
| Prism Central | One, or three plus a virtual IP |

---

## Upgrade order

Use Life Cycle Manager (LCM). At sites with internet access it works out the order itself. At dark sites, or when you upgrade parts one by one, follow the order below.

1. **Prism Central:** inventory, NCC, then Prism Central.
2. **Each cluster:** inventory, NCC, then Foundation, AOS, Cluster Maintenance Utilities and AHV.
3. **Each cluster:** inventory again, then firmware, then NCC.
4. **Services on Prism Central:** Self-Service, Files, Objects and Kubernetes.

Steps and checks are in [Procedures](../../operations/procedures/).

---

## Sources

- [Data resiliency levels](https://portal.nutanix.com/page/documents/details?targetId=Web-Console-Guide-Prism-v7_6:arc-data-resiliency-levels-r.html)
- [Recommended maximum storage use](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA0600000008ducCAA) and [monitoring storage use](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA07V000000Tp1FSAS)
- [Data efficiency, TN-2032](https://portal.nutanix.com/page/solutions/TN-2032-Data-Efficiency:tn-data-efficiency-ecx-c.html)
- [AHV networking best practices](https://portal.nutanix.com/page/documents/solutions/details?targetId=BP-2071-AHV-Networking:bp-ahv-networking-best-practices.html)
- [Recommended upgrade order](https://portal.nutanix.com/page/documents/details?targetId=Life-Cycle-Manager-Guide:top-upgrade-recommended-order-t.html)

## See also

- [Nutanix — How It Works](../how-it-works/)
- [Nutanix — Ports](../ports/)
- [Nutanix — Deploy](../../deploy/)
