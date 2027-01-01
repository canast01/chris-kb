---
tags:
  - architecture
  - vmware
  - vsan
  - vsphere-8
description: "How vSAN works: the two storage designs, where copies are placed, and the way of a write and a read."
---
# vSAN — How It Works

<div class="kb-summary">
How vSAN works: the two storage designs, where copies are placed, and the way of a write and a read.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

vSAN joins the disks inside your hosts into one shared datastore. It keeps copies on different hosts, so that one can fail:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "Virtual machine"
o: "Its host sends each write\nto all copies"
h1: "Host 1:\ncopy"
h2: "Host 2:\ncopy"
h3: "Host 3: witness,\nno data"
v -> o
o -> h1
o -> h2
o -> h3: "only notes"
```

This is a disk with the policy *1 failure, RAID-1*. The witness only decides who is right when the hosts lose each other.

## The Two Designs: OSA and ESA

| | OSA (Original) | ESA (Express), from vSAN 8 |
|---|---|---|
| Disks | Disk groups: 1 cache disk and 1 to 7 capacity disks | No disk groups. All NVMe disks do both jobs |
| When a cache disk fails | The whole disk group is gone | Doesn't exist. Only the failed disk is affected |
| Best protection for most machines | RAID-1 is the fastest | RAID-5 or RAID-6, as fast as RAID-1 |

With OSA, the cache disk is used differently ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/vsan-deployment-administration-and-monitoring/vsan-planning-and-deployment/creating-a-virtual-san-cluster/characteristics-of-a-virtual-san-cluster.html)):

- **Hybrid** (flash and hard disks): 70% is for reads and 30% for writes. Broadcom will drop hybrid in a future release.
- **All-flash:** the cache is only for writes.

## Copies and Hosts

The storage policy says how many failures a disk survives:

| Failures | Method | Hosts you need | 100 GB takes |
|---|---|---|---|
| 1 | RAID-1, a full copy | 3 | 200 GB |
| 1 | RAID-5 with OSA | 4 | 133 GB |
| 1 | RAID-5 with ESA, 3 to 5 hosts | **3** | 150 GB |
| 1 | RAID-5 with ESA, 6 or more hosts | 6 | 125 GB |
| 2 | RAID-6 | 6 | 150 GB |
| 2 | RAID-1 | 5 | 300 GB |
| 3 | RAID-1 | 7 | 400 GB |

ESA chooses between the two kinds of RAID-5 by itself. **Plan one host more than you need.** Otherwise vSAN has nowhere to repair to when a host fails. RAID-5 and RAID-6 don't work with hybrid.

## The Way of a Write

**OSA:**

1. The machine writes. Its host sends the data to every host with a copy.
2. Each host stores it in its cache, and says "done".
3. When **all** have answered, the machine gets its answer.
4. Later, the data moves from the cache to the capacity disks.

**ESA:**

1. The data goes to a small log that is mirrored on two hosts, or on three for RAID-6. This is the *performance leg*.
2. The machine gets its answer.
3. vSAN collects the data and writes it in large pieces, as RAID-5 or RAID-6. This is the *capacity leg*.

That's why RAID-5 is fast with ESA ([VMware](https://blogs.vmware.com/cloud-foundation/2022/09/02/raid-5-6-with-the-performance-of-raid-1-using-the-vsan-express-storage-architecture)).

**In both:** a write is only as fast as the slowest host that has to answer. So a slow network makes every write slow.

## The Way of a Read

vSAN spreads the reads **over all copies**. It doesn't prefer the host where the machine runs, and a vMotion doesn't move the data ([VMware](https://www.vmware.com/docs/vmw-vsan-faqs)).

Only a **stretched cluster** is different: there, a machine reads from its own site, because the line between the sites is slow ([VMware](https://www.vmware.com/docs/vsan-stretched-cluster-guide)).

## The Parts Inside

You see these names in logs and in support cases:

| Name | Job |
|---|---|
| **CLOM** | Decides where copies go, and starts repairs |
| **DOM** | Sends reads and writes to the right hosts |
| **LSOM** | Stores the data on the disks of its host |
| **CMMDS** | Knows which hosts and disks are in the cluster |

Logs on each host: `/var/log/clomd.log`, `/var/log/vsanmgmt.log`, `/var/log/vmkernel.log` and `/var/log/vobd.log`.

For the network, see [Ports](ports.md): hosts use **2233 TCP** and **12321 UDP** between each other.

## Slow Down One Loud Machine

The rule *IOPS limit for object* in the storage policy limits each disk of a machine. `0` means no limit. vSAN counts in steps of 32 KB, so one 64 KB read counts as two ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/using-vsan-policies/about-vsan-policies.html)).

At the limit, the machine has to wait, so **its** disks look slow. Check the policy before you search for a fault.

## See also

- [Component States](component-states.md): what vSAN does when something fails
- [Resync](resync-mechanics.md): how it copies data again
- [Design Standards](design-standards.md)
