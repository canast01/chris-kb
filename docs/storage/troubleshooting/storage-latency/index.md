---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "Find where storage delay comes from: the app, the Linux or VMware host, the network or the array, using checks that only read."
---
# Storage Latency Troubleshooting

<div class="kb-summary">
Find out where a storage delay comes from: the application, the host, the network or the array.

*Applies to: Linux, VMware ESXi, NetApp ONTAP, Dell PowerMax, Pure*
</div>

```d2
direction: down
q1: "Slow for one host or many?" {shape: diamond}
q2: "Does the host see slow storage?" {shape: diamond}
app: "Look at the app, CPU and memory"
q3: "Are all paths working?" {shape: diamond}
path: "Fix the cable, port or zoning"
q4: "Does the array show the same delay?" {shape: diamond}
arr: "Find what's busy on the array"
net: "Check the switches and the host's queues"
q1 -> q2: "One"
q1 -> q4: "Many"
q2 -> app: "No"
q2 -> q3: "Yes"
q3 -> path: "No"
q3 -> q4: "Yes"
q4 -> arr: "Yes"
q4 -> net: "No"
```

!!! note "What was checked"
    The VMware, Linux and NetApp facts come from Broadcom's and NetApp's documents and the Linux manual. The order of steps is general advice. Nothing here was run on a real array.

## Before you begin

- **Access:** use an account that can only read, if you can
- **Gather first:** when it started, which systems are affected, and what changed just before
- **Changes:** get approval before you change anything

## What Counts as Slow?

**Compare with what's normal for that system at that time of day.** There isn't one number that suits everything: large requests take longer than small ones, and an all-flash array should be much faster than one with disks.

If you have no normal figures, Broadcom gives these starting points for VMware:

| Counter | Look into it when |
|---|---|
| **DAVG** (storage and network) | It stays above 10 ms, or reaches 25 ms. Broadcom's articles give both |
| **KAVG** (inside ESXi) | It's 3 ms or more. It should be close to 0 |
| **ABRTS/s and RESETS/s** | They're 1 or more |

## 1. Check a Linux Host

These only read:

```bash
iostat -xz 1 10
sudo multipath -ll
sudo journalctl -k --since "1 hour ago" | grep -iE "i/o error|failed path|reset|timeout"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| `iostat` column | What it means |
|---|---|
| `r_await`, `w_await` | Average time for a read or a write, in ms. **It includes waiting in the queue** |
| `aqu-sz` | How many requests are waiting or being worked on |
| `%util` | How much of the time the disk had work. **On arrays and SSDs, 100% doesn't mean it's full** |

The first block that `iostat` prints is the average since the server started. **Ignore it.**

## 2. Check a VMware Host

Run `esxtop`, then press `u` for disks, `d` for adapters or `v` for virtual machine disks.

| Counter | Where the time goes |
|---|---|
| **GAVG** | The total that the virtual machine sees. It's DAVG plus KAVG |
| **DAVG** | From the adapter to the array and back |
| **KAVG** | Inside ESXi |
| **QAVG** | Waiting in a queue inside ESXi. It's part of KAVG |

| What you see | Look at |
|---|---|
| High DAVG, low KAVG | The array and the network |
| High KAVG | Queues and paths on the host |
| Both low, but the app is slow | The virtual machine: CPU, memory or the app itself |
| Aborts or resets | Lost paths, or an array that doesn't answer in time. **Treat it as urgent** |

## 3. Check the Paths

A failed path pushes all the work onto the others. Check that:

- Every path is there, on **both** switches
- Error counters on the switch ports aren't going up
- For iSCSI and NFS, the packet size (MTU) is the same **all the way** from host to array

## 4. Check the Array

**NetApp ONTAP** shows which part adds the delay:

```text
qos statistics volume latency show -vserver <svm> -volume <volume>
```

| Column with the biggest number | Look at |
|---|---|
| **Network** | Protocol work, or the network and hosts outside |
| **Cluster** | The link between nodes |
| **Data** | The node's processor work |
| **Disk** | The drives |
| **QoS Max** | **A limit someone set.** The array is slowing it down on purpose |

**Dell PowerMax:** use the performance views in Unisphere for PowerMax.
**Pure FlashArray:** use the performance charts in the web page, and `purealert list`.

Compare the **same few minutes** on the host and the array. If the host sees a long delay and the array doesn't, the problem is between them.

## 5. Find What Changed

| Cause | How to spot it |
|---|---|
| Backup, scan or batch job | It happens at the same time each day |
| A noisy neighbor | One volume does far more work than the others |
| Pool nearly full, or a drive rebuild | Array alerts |
| Synchronous replication | **Only writes** are slow. See [Replication Failures](../replication-failures/index.md) |
| Old VMware snapshots | The virtual machine has had snapshots for days |

!!! warning "Don't change these in the middle of a problem"
    Queue depths, path policies, driver settings and QoS limits. A wrong value can make it worse, and some need a restart. **Get the vendor's advice for your exact versions first.** Don't delete snapshots without the owner's approval.

## When to Call the Vendor

- Requests are being aborted, or paths keep failing
- The array has a hardware alert
- Many systems are affected, and you can't see why

Send the times, the volume names, and the figures from the host **and** the array.

## Verify resolution

- Delay is back to normal **at the busiest time of day**, not just now
- Every path is up
- The app's owner agrees that it's fixed

## See also

- [Storage — Troubleshooting Overview](../index.md)
- [Replication Failures](../replication-failures/index.md)
- [VM Performance Issue](../../../virtualization/vmware/operations/troubleshooting/vm-performance-issue.md)
