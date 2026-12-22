---
tags:
  - nutanix
  - architecture
  - aos
  - ahv
description: "How Nutanix works: the Controller VM on every node, the AOS services, the write and read paths, AHV storage redirection, Prism, and what happens when a part fails."
---
# Nutanix — How It Works

<div class="kb-summary">
Every node runs a Controller VM that owns the local disks. Together the Controller VMs present one storage pool to all hosts. This page follows a write and a read through that system, and shows what happens when a disk, Controller VM or node fails.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## The big picture

```d2
direction: down

pc: "Prism Central\nmanages many clusters" {shape: rectangle}

cluster: "One Nutanix cluster" {
  n1: "Node 1" {
    vm: "Guest VMs"
    cvm: "Controller VM"
    d: "Local disks" {shape: cylinder}
    vm -> cvm: "disk I/O"
    cvm -> d: "owns"
  }
  n2: "Node 2" {
    vm: "Guest VMs"
    cvm: "Controller VM"
    d: "Local disks" {shape: cylinder}
    vm -> cvm: "disk I/O"
    cvm -> d: "owns"
  }
  n3: "Node 3" {
    vm: "Guest VMs"
    cvm: "Controller VM"
    d: "Local disks" {shape: cylinder}
    vm -> cvm: "disk I/O"
    cvm -> d: "owns"
  }
  n1.cvm <-> n2.cvm: "data copies"
  n2.cvm <-> n3.cvm: "data copies"
}

pc -> cluster: "HTTPS 9440"
```

There is no separate storage array. Each node adds its own disks, CPU and memory. If you add a node, storage performance grows along with capacity, because the new node brings its own Controller VM.

---

## The Controller VM (CVM)

The CVM is a virtual machine that runs on every node. The storage controllers are passed through to it, so the CVM talks to the disks directly and the hypervisor doesn't sit in between.

- It runs all the AOS services and serves the storage I/O of the VMs on its own node.
- It keeps copies of data on other nodes by talking to their CVMs.
- One CVM at a time also answers on the cluster's virtual IP address and serves the Prism web console.

**If one CVM stops, the guest VMs keep running.** The host sends their I/O to a healthy CVM on another node. The cluster has less protection until the CVM is back, so never stop a second one in the meantime. To stop a CVM on purpose, follow [Procedures](../../operations/procedures/).

Nutanix sizes the CVM when the node is imaged. See [Design Standards](../design-standards/) for the sizes.

---

## The AOS services

| Service | Job | You notice it when |
|---|---|---|
| **Stargate** | Handles every read and write | VMs have high latency, or a host is using a remote CVM |
| **Medusa / Cassandra** | Stores the metadata: which disk holds which piece of data. Spread over all nodes | A node is detached from the metadata ring |
| **Zeus / ZooKeeper** | Stores the cluster configuration: nodes, disks, addresses | Services can't start because they can't read the configuration |
| **Curator** | Background work: rebalancing, moving cold data, cleaning up, rebuilding after a failure | Space isn't freed yet after a large delete |
| **Cerebro** | Snapshots and replication to other sites | Replication falls behind |
| **Genesis** | Starts and stops the other services on its node | `cluster status` shows a service down |
| **Prism** | Web console and API | You can't sign in on port 9440 |
| **Acropolis** | Manages VMs, networks and high availability on AHV | VM power or migration tasks fail |

---

## What happens on a write

```d2
direction: right

vm: "Guest VM writes"
sg: "Stargate\non the local CVM"
q: "Small random burst,\nor large sequential?" {shape: diamond}
op: "OpLog\nfast write buffer" {shape: cylinder}
es: "Extent store\npermanent location" {shape: cylinder}
rem: "Another node's CVM\nkeeps the second copy" {shape: cylinder}
ack: "Write confirmed to the VM"

vm -> sg
sg -> q
q -> op: "random burst"
q -> es: "sequential or sustained"
op -> rem: "copied before confirming"
es -> rem: "copied before confirming"
rem -> ack
op -> es: "drained later, in order" {style.stroke-dash: 4}
```

1. Stargate on the local CVM receives the write and looks at the pattern.
2. Bursts of random writes go to the **OpLog**, a buffer on fast disks. Sequential and sustained writes go straight to the **extent store**.
3. Either way, AOS writes the extra copies to other nodes **before** it confirms the write to the VM. With replication factor 2, that means two copies on two nodes.
4. Data in the OpLog is later merged and moved to the extent store.

A confirmed write is therefore already safe against the loss of a node.

## What happens on a read

1. Stargate checks the **unified cache** in the CVM's memory.
2. If the data isn't there, it reads the local disks.
3. If the data is only on another node, it reads it over the network. When a VM keeps reading remote data, AOS moves that data to the VM's node. After a live migration, performance therefore recovers over time without any action from you.

---

## How data is stored

| Term | Meaning |
|---|---|
| **Storage pool** | All the physical disks in the cluster. Normally there is only one |
| **Storage container** | A slice of the pool with its own settings, such as replication factor and compression. ESXi sees it as a datastore |
| **vDisk** | One virtual disk of a VM |
| **Extent** | A piece of a vDisk's data |
| **Extent group** | A 1 MB or 4 MB file on a physical disk that holds extents |

- **Snapshots and clones** don't copy data. New writes go to a new place, and each snapshot has its own full map. Long snapshot chains don't slow down reads the way they do on some platforms.
- **Tiering:** hot data stays on the fast disks. Cold data moves down to slower disks in the background, on clusters that have both.
- **Erasure coding (EC-X)** replaces extra copies of cold data with parity, to save space. See [Design Standards](../design-standards/#erasure-coding-ec-x).

---

## AHV

AHV is Nutanix's own hypervisor, built on KVM. You manage it with Prism or the `acli` command.

!!! warning "Don't manage AHV VMs with virsh"
    AOS keeps the VM configuration itself. Changes made with `virsh` or libvirt behind its back can be lost or can break the VM. Use Prism or `acli`. The one common exception is `virsh list`, which only shows what is running.

**How a VM's disk reaches the CVM:** each host runs an iSCSI redirector. It connects the VM's disks to Stargate on the local CVM. If the local Stargate stops answering, the redirector sends the I/O to a healthy one on another node, and returns to the local one after it recovers. The VM only sees a short pause.

**Networking:** the host uses an Open vSwitch bridge called `br0` for the physical network cards. A second bridge, `virbr0`, only carries traffic between the host and its own CVM. Never remove the CVM from either one.

---

## What happens when something fails

| Failure | What AOS does | What you should do |
|---|---|---|
| Disk | Rebuilds the lost copies on other disks | Replace the disk after Prism says it's ready to remove |
| CVM | Hosts use a CVM on another node | Find out why. Don't touch other nodes until it's back |
| Node | On AHV, high availability restarts its VMs elsewhere, and AOS rebuilds the lost copies | Check that data resiliency returns to **OK** |
| Second failure before the rebuild finishes | With replication factor 2, data may be unavailable | Open a priority 1 case. Don't restart things to "fix" it |

The rebuild needs free space on the remaining nodes. That's why you should stay below the cluster's **resilient capacity**, shown in Prism.

---

## Prism Element and Prism Central

| | Prism Element | Prism Central |
|---|---|---|
| Runs on | The CVMs of each cluster | Its own VM, or three VMs for availability |
| Manages | One cluster | Many clusters |
| Use it for | Hardware, storage, expanding the cluster | VMs, policies, roles, disaster recovery, categories |
| If it's down | The cluster keeps running | The clusters keep running, but central policies and features can't be changed |
| Address | `https://<cluster-ip>:9440` | `https://<prism-central-ip>:9440` |

Several products run on Prism Central: Flow (network security), Self-Service (formerly Calm), Files, Objects and Nutanix Kubernetes products (formerly Karbon).

---

## Sources

- [Nutanix Bible: AOS storage](https://www.nutanixbible.com/4c-book-of-aos-storage.html)
- [Nutanix Bible: AHV architecture](https://www.nutanixbible.com/5a-book-of-ahv-architecture.html)
- [AHV networking best practices](https://portal.nutanix.com/page/documents/solutions/details?targetId=BP-2071-AHV-Networking:bp-ahv-networking-best-practices.html)

## See also

- [Nutanix — Design Standards](../design-standards/)
- [Nutanix — Internals](../../internals/)
- [Nutanix — Deploy](../../deploy/)
