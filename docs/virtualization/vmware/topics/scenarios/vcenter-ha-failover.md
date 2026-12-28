---
tags:
  - scenarios
  - vcenter
  - vmware
  - vsphere-8
description: "vCenter HA switched to the other node: what the states mean, how the cluster heals, and what to do when it does not."
---
# vCenter HA — Passive Node Failover

<div class="kb-summary">
vCenter HA switched to its second copy. Check that it is healthy again, or repair it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

vCenter HA has three VMs. They only talk to each other over a **private vCenter HA network**.

```d2
direction: down

users: "Users and hosts"
net: "vCenter HA network\nless than 10 ms" {
  a: "Active\nthe vCenter you use"
  p: "Passive\na live copy"
  w: "Witness\nonly votes"
  a -> p: "copies data"
  a -> w: "heartbeat"
  p -> w: "heartbeat"
}
users -> net.a: "vCenter address"
```

If the active node fails, the passive node takes over the vCenter address. Running VMs aren't affected.

## What does the state mean?

Select the vCenter, then **Configure → vCenter HA**.

| State | Meaning | Can it fail over? |
|---|---|---|
| **Healthy** | All three nodes work and the data is in sync | Yes |
| **Degraded** | One node is missing, or copying fails | **No** |
| **Isolated** | The nodes can't reach each other. The active node **stops working** | No |

Source for this page: "vCenter High Availability" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## After a failover

**Degraded is normal at first.** The old active node is missing. When it is back, it becomes the new passive node by itself, copies the data, and the state goes back to healthy.

1. Check that you can log in, and that all hosts are **Connected**.
2. Find the old active VM. Is it on? Is its host healthy?
3. Repair the cause: host, storage or network.
4. Wait until the state is **Healthy**.
5. Find out why it happened. On each node:

    ```bash
    grep -iE 'isolated|lost master|timed out|timeout' /var/log/vmware/vcha/vcha.log | tail -40
    ```

`Node is isolated` on the old active node points to the network ([KB 431234](https://knowledge.broadcom.com/external/article/431234)). If the roles keep changing, check the vCenter HA network for lost packets and delay ([KB 430364](https://knowledge.broadcom.com/external/article/430364)).

## A node doesn't come back

**Only if vCenter HA was set up automatically:** in **Configure → vCenter HA**, select **Redeploy** next to the passive or witness node.

If it was set up by hand, the node must be created by hand too. Plan that as a change.

## Isolated: vCenter doesn't answer

**First repair the network.** When the nodes see each other again, they rejoin by themselves and vCenter works again.

!!! danger "Only if the network can't be repaired: call Broadcom support first"
    The manual describes how to remove vCenter HA from one node, so that it runs alone. It deletes the other nodes, and the wrong choice loses data. **Don't delete a node or force a failover** while you aren't sure which copy is the newest.

## Planned failover test

Do this only with an approved change, a new backup and a **Healthy** state: **Configure → vCenter HA → Initiate Failover**. Let it synchronise first. vCenter is away for some minutes.

For work on a node, use **Edit → Maintenance Mode**. Copying continues, but nothing fails over by itself.

## Backup

- Back up only the **active** node.
- Before a restore, switch off and delete **all three** nodes. The restored vCenter runs alone, then you set up vCenter HA again.
- vCenter HA isn't a backup. Mistakes are copied too.

## Verify

- [ ] The state is **Healthy**, with three nodes
- [ ] Each node runs on a different host
- [ ] The delay between the nodes is below 10 ms
- [ ] A new file-based backup exists
- [ ] The cause is written down

## See also

- [vCenter down](vcenter-down.md)
- [vCenter Backup](../../operations/runbooks/vcenter-backup.md)
- [Scenarios](index.md)
