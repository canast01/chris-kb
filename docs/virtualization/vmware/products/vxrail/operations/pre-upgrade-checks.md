---
tags:
  - operations
  - vxrail
description: "Checks before a VxRail update: Update Advisor Report, VxVerify, vSAN, space for one node less, backups and what gets updated in which order."
---
# VxRail — Checks Before an Update

<div class="kb-summary">
Find what would stop the update, some days before it starts.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Update Advisor\nReport"
b: "VxVerify"
c: "All green?" {shape: diamond}
d: "Backups, then\nstart the update"
e: "Fix, or ask Dell"
a -> b -> c
c -> d: "yes"
c -> e: "no"
e -> b
```

## Before you begin

- [ ] You read Dell's release notes for the target version
- [ ] The path from **your** version to the target is allowed
- [ ] Backup, monitoring and other tools support the new vSphere version
- [ ] The time is agreed. Nodes are updated **one after the other**, so more nodes need more time

## 1. Update Advisor Report

VxRail Manager makes it for each target version. Connected clusters [check again every 24 hours](https://www.dell.com/support/manuals/en-us/vxrail-software/vxrail-8.x_admin_guide/upgrade-workflow-for-lcm?guid=guid-088a1df8-a8f3-4730-ab15-4647b4ed9597&lang=en-us). Green, yellow and red show how much there is to do. Without an internet connection, [upload the small check files first](install-upgrade.md).

## 2. VxVerify

Dell's own check, which looks at more than the report: services, space, names, time, iDRAC and vSAN on each node. For each error it gives the number of a Dell article.

Get the **newest** version from [Dell's article](https://www.dell.com/support/kbdoc/en-us/000021527/vxrail-how-to-run-vxverify), and follow its steps. Run it **some days before**, and again on the day.

## 3. Your own look

- [ ] vSAN is healthy, and nothing is copying
- [ ] **No node is in maintenance mode.** [VxVerify reports that as a failure](https://www.dell.com/support/kbdoc/en-us/000043141/vxrail-node-healthcheck-fails-for-test-maintmode?lang=en)
- [ ] The cluster has room for **one node less**: memory, processor and vSAN space
- [ ] DRS is fully automatic, so that VMs can move away
- [ ] No VM is tied to one node: a mounted ISO file, a passed-through device, or a rule that blocks moving
- [ ] The passwords for vCenter, ESX and iDRAC work, and don't end soon

## 4. The way back

- [ ] A fresh file backup of vCenter, if VxRail manages it
- [ ] A backup of [VxRail Manager](backup-restore.md)
- [ ] The snapshots that Dell's procedure asks for
- [ ] You know that **you can't simply go back**. If it stops in the middle, call Dell, and don't repair single parts yourself

## What the update does

1. VxRail Manager
2. vCenter, if VxRail manages it
3. The nodes, one by one: move VMs away, maintenance mode, update, restart, back in

VMs keep running, because they move first. ([Dell: upgrade information](https://www.dell.com/support/kbdoc/en-us/000020129/vxrail-upgrade-information))

Nothing here was run on a production system.

## See also

- [Install and Upgrade](install-upgrade.md)
- [Update Problems](lcm-failure-triage.md)
- [After a Change](post-change-validation.md)
- [VMware — Going Back](../../../reference/upgrade-readiness/rollback-planning.md)
