---
tags:
  - reference
  - vsan
description: "The first vSAN checks: health, objects, resync, network and capacity, with commands that only read."
---
# vSAN Quick Reference

<div class="kb-summary">
The first checks for vSAN, with commands that only read.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Skyline Health"
b: "Is data unavailable?" {shape: diamond}
c: "Touch nothing,\ncall support"
d: "Is it copying data?" {shape: diamond}
e: "Let it finish.\nWatch the space"
f: "Follow the\nhealth check"

a -> b
b -> c: yes
b -> d: no
d -> e: yes
d -> f: no
```

## In vCenter

Open the cluster, then **Monitor → vSAN**:

| Page | It shows |
|---|---|
| **Skyline Health** | All checks. Start here |
| **Virtual Objects** | Which VMs have a problem |
| **Resyncing Objects** | What is being copied, and how long it still takes |
| **Capacity** | Used space and the two limits |

## On a host

```bash
esxcli vsan cluster get                      # does it see all members?
esxcli vsan health cluster list              # all health checks
esxcli vsan debug object health summary get  # is any data unavailable?
esxcli vsan debug resync summary get         # is it copying?
esxcli vsan network list                     # which VMkernel port?
esxcli vsan storage list                     # its disks
```

Test the network to another host. Use the port from `esxcli vsan network list`:

```bash
vmkping -I vmk2 -d -s 1472 <other-vsan-ip>   # MTU 1500
vmkping -I vmk2 -d -s 8972 <other-vsan-ip>   # MTU 9000, if you use it
```

## What to do

| What you see | Do this |
|---|---|
| **Data unavailable** | Don't restart anything. [vSAN disk failure](../../topics/scenarios/vsan-disk-component-failure.md), and call support |
| **Reduced redundancy** | Data is there, but less protected. [Degraded objects](../../operations/runbooks/vsan-degraded-objects.md) |
| **Hosts don't see each other** | [Split cluster](../../topics/scenarios/vsan-stretched-cluster-split-brain.md), or the vSAN network |
| **Witness is gone** | [Witness unreachable](../../topics/scenarios/vsan-witness-unreachable.md) |
| **Almost full** | [Capacity alarm](../../topics/scenarios/vsan-capacity-alarm.md) |
| **Resync doesn't end** | Check space, network and failed disks |

!!! danger "Before you put a host in maintenance mode"
    Check that no data has reduced redundancy and that nothing resyncs. Otherwise, the next host that goes away can make data unavailable.

## See also

- [vSAN commands in full](../../products/vsan/operations/cli-reference.md)
- [vSAN capacity check](../../operations/runbooks/vsan-capacity-check.md)
