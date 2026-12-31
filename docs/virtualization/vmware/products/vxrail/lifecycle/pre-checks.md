---
tags:
  - vxrail
description: "Check a VxRail cluster before an update or a repair: VxRail Manager, vCenter, vSAN, hardware, DNS, time and backups, with clear reasons to stop."
---
# VxRail — Checks Before a Change

<div class="kb-summary">
Fifteen minutes before each update or repair. One "no" means: stop.

*Applies to: Dell VxRail 8.0*
</div>

## Before you begin

Do this **on the same day**, shortly before the change. Yesterday's check doesn't count.

## The checks

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "VxRail Manager"
b: "vCenter and hosts"
c: "vSAN: no resync"
d: "Hardware"
e: "DNS, time, backup"
g: "All good: start"
a -> b -> c -> d -> e -> g
```

| Part | Must be true |
|---|---|
| **VxRail Manager** | Page opens, health is green, no failed or running job, passwords work |
| **vCenter** | All hosts *Connected*, none in maintenance mode, no red alarm |
| **DRS** | On and *fully automated*, so that hosts can empty themselves |
| **vSAN** | Skyline Health green, all objects healthy, **no resync** |
| **Space** | One node can be missing, for VMs **and** for data |
| **Hardware** | No warning in VxRail Manager or iDRAC |
| **DNS and time** | Names work in both directions, all clocks agree |
| **Backup** | VxRail Manager, vCenter and important VMs, from today |

On one host, only reading:

```bash
esxcli vsan health cluster list                 # all tests green?
esxcli vsan debug resync summary get            # must be 0
esxcli vsan debug object health summary get     # only "healthy" has objects
```

## Stop if

- vSAN is copying data, or an object isn't healthy
- A VM can't move: a CD image is connected, or it's tied to one host
- There is no backup from today
- The Update Advisor Report is **red**

Dell also checks the hosts before the update. A host that stays in maintenance mode **stops the update**.

## Between the nodes

After each node: wait until vSAN has finished copying and is green. **Then** the next one.

Sources: Dell's VxRail 8.0.x Administration Guide, [Dell: prepare an upgrade](https://www.dell.com/support/kbdoc/000200768), [Dell: maintenance mode check](https://www.dell.com/support/kbdoc/en-us/000043141/vxrail-node-healthcheck-fails-for-test-maintmode). Nothing here was run on a real system.

## See also

- [Plan the update](upgrade-planning.md)
- [Check after the update](post-upgrade-validation.md)
