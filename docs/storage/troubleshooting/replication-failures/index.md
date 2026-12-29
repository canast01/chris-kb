---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "What to do first when storage replication stops or falls behind: protect both copies, find the cause, then use the right product page."
---
# Replication Failures Troubleshooting

<div class="kb-summary">
What to do first when replication stops or falls behind: protect both copies, find the cause, then use the page for your product.

*Applies to: SRDF, SnapMirror, RecoverPoint, vSphere Replication, Veeam*
</div>

!!! danger "The wrong action can overwrite your newest data"
    **Don't resume, resync, restore, reverse, fail over or delete anything just to clear an error.** First find out which copy has the right data. This page has no commands that change replication.

```d2
direction: down
q1: "Do you know which copy is right?" {shape: diamond}
stop: "STOP. Protect every copy"
call: "Call the vendor"
q2: "Is it stopped, or just behind?" {shape: diamond}
beh: "Find out what's slowing it down"
why: "Find out who or what stopped it"
own: "Data owner agrees on the direction"
two: "A second person checks it"
act: "One approved action"
q1 -> stop: "No"
stop -> call
q1 -> q2: "Yes"
q2 -> beh: "Behind"
q2 -> why: "Stopped"
why -> own -> two -> act
```

## Before you begin

- **Access:** use an account that can only read, if you can
- **Gather first:** when it started, which systems are affected, and what changed just before
- **Changes:** get approval before you change anything

- **People:** know who owns the data, and who can decide to switch sites

## First Steps

1. Write down the time, the exact message and the state **at both sites**
2. Work out how old the second copy is. That's how much you'd lose if the main site failed **now**
3. Tell the data owner if it's older than you agreed (the RPO)
4. Check that **only one side** can be written to
5. Keep the snapshots and logs at both sites. Don't clean up yet
6. Find out what changed: network, firewall, password, certificate, space or an update

A check that fails, or shows nothing, means **you don't know**. It doesn't mean it's healthy.

## Use the Page for Your Product

| Product | Check that only reads | Then go to |
|---|---|---|
| **SRDF/S** | `symrdf -g <DgName> query` | [SRDF/S — Common Issues](../../products/dell/srdf-s/troubleshooting/common-issues.md) |
| **SRDF/A** | `symrdf -g <DgName> query` | [SRDF/A — Common Issues](../../products/dell/srdf-a/troubleshooting/common-issues.md) |
| **SnapMirror** | `snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,last-transfer-error` | [SnapMirror — Common Issues](../../products/netapp/snapmirror/troubleshooting/common-issues.md) |
| **RecoverPoint** | `get_system_status` | [RecoverPoint — Common Issues](../../products/dell/recoverpoint/troubleshooting/common-issues.md) |
| **vSphere Replication** | The replication status in the vSphere Client | [vSphere Replication — Common Issues](../../../virtualization/vmware/products/vsphere-replication/troubleshooting/common-issues.md) |
| **Veeam** | The replication job's last session in the console | [Veeam — Known Issues](../../../backup/products/veeam/troubleshooting/known-issues.md) |

Before any SRDF change, follow the [SRDF safety steps](../../products/dell/srdf-a/operations/procedures.md#before-any-srdf-change).

## It's Running, but Falling Behind

| Likely cause | How to check |
|---|---|
| More changes than usual | Compare the write rate with last week. Look for a batch job, a restore or a data load |
| The link is too slow or shared | Compare its traffic with its limit, at the busiest time |
| Packets are being lost | Ask the network team for error counters |
| Someone set a speed limit | Check the throttle on the replication |
| The second site is slow or full | Check its alerts and free space |

**Is it catching up?** Check twice, 15 minutes apart. If the gap grows, it won't fix itself.

!!! warning "A speed test uses the same link"
    Running `iperf3` between sites can slow replication down even more. Agree a time with the network team first.

## It Has Stopped

| Likely cause | How to check |
|---|---|
| The link failed | Test the replication ports between both sites |
| A password or certificate ended | Read the exact error |
| No space at the second site | Check the pool, volume or journal |
| Someone paused it for work | Check the change records |
| The two sides no longer share a starting point | Read the exact error, then **call the vendor** |

**When the link comes back, don't resume straight away.** The second copy may be old but complete. A restart that fails halfway could leave you with **no usable copy**.

## When to Tell the Incident Lead

- The copy is older than the business agreed
- Both sites have a problem at the same time
- Both sides may have been written to
- Nobody is sure which copy is right

Switching to the second site is a **business decision**. Don't do it only to fix replication.

## Verify resolution

- Replication is healthy, **and the gap has closed**
- It stayed that way through the busiest time of day
- Only the right side can be written to
- A test recovery works. A healthy status alone doesn't prove it
- The cause is written down

## See also

- [Storage — Troubleshooting Overview](../index.md)
- [Storage Latency](../storage-latency/index.md)
- [Storage — Known Issues](../known-issues.md)
