---
tags:
  - architecture
  - vmware
  - vsan
  - vsphere-8
description: "What active, absent, degraded and stale mean in vSAN, when the repair starts, and what you should do."
---
# vSAN — Component States

<div class="kb-summary">
What active, absent, degraded and stale mean in vSAN, when the repair starts, and what you should do.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

vSAN cuts each disk of a machine into parts, called *components*, on different hosts. When one is missing, **the reason decides when the repair starts:**

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Component is missing"
q: "Does vSAN know that\nthe disk is broken?"
d: "DEGRADED"
b: "ABSENT"
r: "Repair starts now"
w: "Wait 60 minutes"
k: "Back in time? Only the\nchanges are copied"
a -> q
q -> d: "yes"
q -> b: "no"
d -> r
b -> w
w -> k: "back"
w -> r: "not back"
```

!!! warning "Absent doesn't turn into degraded"
    An older version of this page said that. They are two different cases. A **degraded** part is repaired at once. An **absent** part is repaired after 60 minutes, and it stays *absent* until then ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/7-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/failure-handling-in-virtual-san/component-failure-states-in-virtual-san.html)).

## The States

| State | What it means | Typical reason | What you do |
|---|---|---|---|
| **Active** | All good | | Nothing |
| **Absent** | Not there, and it may come back | Host restarts, network is down, maintenance mode, somebody pulled a disk | Bring the host back within 60 minutes |
| **Degraded** | Broken for good | Cache disk, capacity disk or storage controller failed | Check that the repair runs. Replace the part |
| **Active, stale** | Back, but it missed some writes | Several hosts failed, and one came back | Bring back the other hosts. **Don't delete anything** |
| **Reconfiguring** | vSAN builds a new layout | You changed the storage policy | Wait |

**Until the repair is done, one more failure can cost you data** when the policy only allows one failure. So don't put another host into maintenance now.

## Look at It

In the vSphere Client: *cluster → Monitor → vSAN → Virtual Objects* and *Resyncing Objects*. Or on a host:

```bash
# How many objects are healthy, and how many aren't
esxcli vsan debug object health summary get

# How much is still to copy
esxcli vsan debug resync summary get
```

## The 60 Minutes

The time is there so that a simple restart doesn't copy terabytes. You can change it at *cluster → Configure → vSAN → Services → Advanced Options → Object Repair Timer* ([Broadcom](https://knowledge.broadcom.com/external/article/327031)).

- **Leave it at 60 minutes.** That's the recommended value.
- **Need more time for one job?** Raise it before you start, and set it back after. While you wait, the data has less protection.
- **You know the host won't come back?** Don't wait: use *Repair objects immediately* in the vSAN health check.

## Repair Doesn't Start?

1. **Enough hosts?** With three hosts and RAID-1, there is no fourth host to repair to. vSAN waits until the host is back.
2. **Enough free space?** See *Monitor → vSAN → Capacity*.
3. **Less than 60 minutes** for an absent part? Then it's normal.

## Object Is Inaccessible

Too many parts are missing, and the machine can't use its disk any more.

1. **Don't delete anything, and don't remove disks or hosts from vSAN.** The data is often still there.
2. Find out which hosts are missing. Bring back their network or power first.
3. Still not back? Open a case with Broadcom Support with the highest severity: [Escalation](../troubleshooting/escalation.md).
4. Restore from a backup when support says that the data is lost.

```bash
# Which objects are affected
esxcli vsan debug object list | grep -i inaccessible
```

## See also

- [Resync](resync-mechanics.md): how vSAN copies data again
- [Health Checks](../operations/health-checks.md)
- [Common Issues](../troubleshooting/common-issues.md)
