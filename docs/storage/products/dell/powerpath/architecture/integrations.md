---
tags:
  - architecture
  - dell
description: "How PowerPath works beside Windows MPIO, Linux multipath, VMware, AIX and monitoring tools."
---
# PowerPath — Integrations

<div class="kb-summary">
How PowerPath works beside Windows, Linux, VMware, AIX and monitoring tools.

*Applies to: PowerPath*
</div>

**Only one tool should manage the paths to each disk.** Most problems here come from two tools doing the same job.

```d2
direction: down
d: "Disk on a Dell array"
q: "Which tool manages it?" {shape: diamond}
p: "PowerPath only"
n: "The system's own tool only"
b: "Both: errors, wrong device names" {shape: hexagon}
d -> q
q -> p: "good"
q -> n: "good"
q -> b: "bad"
```

## Linux

| | PowerPath | Linux multipath |
|---|---|---|
| Device names | `/dev/emcpowera` | `/dev/mapper/...` |
| Settings | `powermt` | `/etc/multipath.conf` |
| License | Needed | Part of Linux |

Dell's Linux guide has you turn off Linux multipath, rebuild the startup image and restart. Do this **before** the server holds data. On a live server, plan downtime. See [Two multipath tools](../troubleshooting/common-issues.md#two-multipath-tools).

## Windows

- Check which tool manages each disk with `mpclaim -s -d` and `powermt display dev=all`. The first command only lists disks.
- After an adapter driver update, compare every path with your list.
- In a cluster, check **every** node, not only the active one.

## VMware

PowerPath/VE is the version for ESXi. Before each ESXi update, check in Dell's E-Lab Navigator that your PowerPath/VE version supports it. After zoning work, check the paths on **every** host in the cluster.

## AIX

PowerPath disks are called `hdiskpower`, not `emcpower`. Use Dell's guide for AIX, because the setup and saved settings work differently.

## Monitoring

Your monitoring should alert on:

- A dead path
- A device or path that's on your list but **missing** from the output
- A check that **failed** or returned nothing

Test all three before you trust it. See [If you write your own checks](../operations/scripts.md#if-you-write-your-own-checks).

## See also

- [How it works](how-it-works.md)
- [Design standards](design-standards.md)
