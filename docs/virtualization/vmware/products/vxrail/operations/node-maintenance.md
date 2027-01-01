---
tags:
  - operations
  - vxrail
description: "Put one VxRail node into maintenance mode, do the work, and bring it back: which vSAN choice to use, and what to wait for."
---
# VxRail — Take One Node Out of Service

<div class="kb-summary">
Take one node out, do the work, and bring it back safely.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "vSAN healthy,\nnothing copying?" {shape: diamond}
x: "Fix that first"
b: "Maintenance mode"
c: "Do the work"
d: "Leave maintenance\nmode"
e: "Wait until vSAN\nhas finished"
f: "Next node"
a -> x: "no"
a -> b: "yes"
b -> c -> d -> e -> f
```

**One node at a time.** The next one only when vSAN has finished copying.

## Before you begin

- [ ] The vSAN health page has no errors, and **Cluster > Monitor > vSAN > Resyncing Objects** is empty
- [ ] No VxRail update is running, and no other node is in maintenance mode
- [ ] The other nodes have enough memory and space for the VMs and data of this one
- [ ] You can sign in to this node's iDRAC. The address is at **Configure > VxRail > iDRAC Configuration** on the host
- [ ] For a part that Dell replaces: the service request is open, and you follow **Dell's** steps for your model

## Which vSAN choice?

| Choice | What it does | Use it for |
|---|---|---|
| **Ensure accessibility** | Copies only what VMs need to keep running. Quick | A restart, or short work. **The normal choice** |
| **Full data migration** | Copies **everything** to other nodes. Slow, needs space | Long work, or a node that leaves for good |
| **No data migration** | Copies nothing. **VMs can lose their disks** | Only when Dell or Broadcom support tells you |

With *Ensure accessibility*, some data has **one copy less** until the node is back. If a second node fails in that time, [data can be lost](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/working-with-members-of-vsan-cluster-in-maintenance-mode.html).

By default, vSAN waits **60 minutes** before it builds the missing copies elsewhere. For longer work, plan for that extra copying.

## Out

1. In the vSphere Client, right-click the node: **Maintenance Mode > Enter Maintenance Mode**.
2. Pick the vSAN choice from above. Read the warnings.
3. If DRS isn't fully automatic, move the VMs yourself, or apply its suggestions.
4. Wait until the node **shows** maintenance mode. Only then restart or switch it off.

A *vSAN File Service* VM on this node switches itself off. [That's normal](https://www.dell.com/support/kbdoc/en-us/000194098/how-to-put-the-esxi-host-in-maintenance-mode-when-vsan-file-service-is-enabled).

## Back in

1. Watch the start in iDRAC, until the node is connected again in vCenter.
2. **Maintenance Mode > Exit Maintenance Mode**.
3. Open **Cluster > Monitor > vSAN > Resyncing Objects**, and wait until it's empty.
4. Run the vSAN health check again.

## Verify

- [ ] The node is connected, and has no new alarms
- [ ] vSAN is healthy, and nothing is copying
- [ ] The VxRail pages show the node and its parts as healthy
- [ ] VMs run on it again

Nothing here was run on a production system.

Sources: [Dell: maintenance mode for a restart](https://www.dell.com/support/kbdoc/en-us/000021829/vxrail-how-to-put-a-node-into-maintenance-mode-for-reboot), [Dell: restart the nodes one by one](https://www.dell.com/support/kbdoc/en-us/000200768/dell-vxrail-customer-upgrade-preparation-guide), [Broadcom: vSAN maintenance mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/working-with-members-of-vsan-cluster-in-maintenance-mode/place-a-member-of-vsan-cluster-in-maintenance-mode.html).

## See also

- [Check One Node](node-health-review.md)
- [Maintenance Windows](maintenance-window.md)
- [VxRail — vSAN Alerts](../troubleshooting/vsan-alerts.md)
