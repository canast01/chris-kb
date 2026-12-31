---
tags:
  - vxrail
description: "What to do when a VxRail update stops half way, why there is no simple way back, and a checklist for replacing a node."
---
# VxRail — Failed Update and Node Replacement

<div class="kb-summary">
An update has stopped, or a node must be replaced.

*Applies to: Dell VxRail 8.0*
</div>

## Before you begin

Get a support case with Dell open **first**. For a node, also create the steps for your model in Dell **SolVe Online**. Dell warns of data loss without them.

## An update has stopped

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Update stopped"
b: "Are the VMs running?"
c: "Don't start\nanything again"
d: "Collect logs,\nopen a Dell case"
e: "Repair the cause,\ncontinue the update"
h: "First help the VMs:\nstart them elsewhere"
a -> b
b -> c: "yes"
b -> h: "no"
h -> d
c -> d -> e
```

**Plan to go forward, not back.** I found no Dell description of a simple way back to the old version. A backup restores VxRail Manager or vCenter, **not the whole cluster**.

- A mix of old and new nodes runs for some time. That's normal during an update.
- **Don't** restart the update again and again.
- **Don't** update a single host by hand.
- **Don't** delete VxRail Manager.

## Replace a node

**Before**

- [ ] Dell has confirmed that the **node** is the problem
- [ ] Name, addresses, serial number and version are written down
- [ ] vSAN is healthy, with no resync
- [ ] The other nodes have room for all VMs **and** the data

**Take it out**

1. Choose the right option for maintenance mode:

    | Option | When |
    |---|---|
    | **Full data migration** | The node doesn't come back. Needs enough hosts and space |
    | Ensure accessibility | Only for a short restart |

2. Wait until vSAN has finished.
3. Follow Dell's SolVe steps to remove the node.

**Put the new one in**

1. The new node needs a version that fits your cluster. Dell tells you which.
2. Add it with **VxRail Manager**, not by hand in vCenter.
3. Wait until vSAN has finished copying.

**After**

- [ ] The node is green in VxRail Manager
- [ ] All vSAN objects are healthy
- [ ] VxRail Manager has a new backup

Sources: Dell's VxRail 8.0.x Administration Guide, from Dell Support. Nothing here was run on a real system.

## See also

- [Update problems](../troubleshooting/lcm-failures.md)
- [Get help from Dell](../troubleshooting/escalation.md)
