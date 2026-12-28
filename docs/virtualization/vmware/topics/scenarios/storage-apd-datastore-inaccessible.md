---
tags:
  - scenarios
  - vmware
description: "All paths to a datastore are down: how to tell APD from PDL, what vSphere HA does, and how to recover the datastore and the VMs."
---
# Storage APD — Datastore Inaccessible

<div class="kb-summary">
A datastore is gone. Find out if it is coming back, repair the storage, then recover the VMs.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

Call the storage team **now**. The repair is almost always outside ESXi: a switch, a cable, the array or a change.

```d2
direction: down

a: "Datastore\ninaccessible"
b: "What does the\nhost say?" {shape: diamond}
c: "APD: all paths down.\nIt may come back"
d: "PDL: the array says\nit is gone for good"
e: "Repair the storage.\nHost retries"
f: "Find out why. LUN\nremoved by mistake?"
g: "Check VMs"

a -> b
b -> c: "dead"
b -> d: "not connected"
c -> e
d -> f
e -> g
f -> g
```

## Step 1: How big is it?

| Affected | Look at |
|---|---|
| One datastore, all hosts | The LUN, volume or export on the array |
| One datastore, some hosts | Zoning, LUN mapping, host group |
| All datastores, one host | The host's adapter, cable or switch port |
| All datastores, all hosts | Storage network or the whole array |

Ask first: **did somebody change something?** Removing a LUN without unmounting it causes exactly this.

## Step 2: APD or PDL?

```bash
esxcli storage core device list -d <device-id> | grep -i status
```

| Status | Meaning |
|---|---|
| `on` | Connected |
| `dead` | **APD.** The timer runs |
| `dead timeout` | **APD**, and the 140 seconds are over |
| `not connected` | **PDL** |

Source: "Verify the Connection Status of a Storage Device" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

Then find the first event:

```bash
grep -iE 'apd|permanent|0x5 0x25 0x0' /var/run/log/vmkernel.log | tail -40
grep -i 'storage.apd' /var/run/log/vobd.log | tail -20
```

`0x5 0x25 0x0` (*Logical Unit Not Supported*) means PDL ([KB 318712](https://knowledge.broadcom.com/external/article/318712)).

## What do the VMs do?

| | APD | PDL |
|---|---|---|
| Host | Retries for 140 seconds, then stops its own requests | Stops at once |
| VMs | Keep trying. The guest may hang, or set its disk to read-only | Lose their disk |
| HA can restart them elsewhere | If it is set up for APD, and another host still sees the datastore | If it is set up for PDL, and another host still sees the datastore |

Check the setting: **Cluster → Configure → vSphere Availability → Edit → Failures and Responses**, *Datastore with PDL* and *Datastore with APD*. **Don't change it during the outage.**

If **no** host sees the datastore, HA can't help. Only the storage repair can.

## Step 3: Repair

**APD:** repair the storage or the network. The host continues by itself when a path is back.

**PDL:** if the LUN was removed by mistake, the storage team maps it again with the **same** identity. If it is really gone, restore the VMs from backup.

!!! danger "Don't make it worse"
    - **Don't format or create a new datastore** on the LUN when vSphere offers it. That destroys the data.
    - **Don't remove or unregister** VMs just because they are *inaccessible*. They come back with the datastore.
    - **Don't restart all hosts** as a first step.

When the storage team says that it's repaired, rescan:

```bash
esxcli storage core adapter rescan --all
esxcli storage core path list | grep -c 'State: dead'
```

For NFS, check with `esxcli storage nfs list` that the datastore is accessible and mounted.

If a host still shows the device as dead, it may need a restart ([KB 318850](https://knowledge.broadcom.com/external/article/318850)). Empty it first: [maintenance mode](../../operations/runbooks/esxi-host-maintenance.md).

## Step 4: Recover the VMs

1. Check what HA restarted: [how](vm-inaccessible-ha-failover.md#step-2-what-did-ha-do).
2. Test the other VMs from **inside**. A green VM can have a read-only disk. Restart those, after asking the owner.
3. Have databases checked by their owners.
4. Check for VMs that need [consolidation](vm-snapshot-consolidation-required.md). A backup may have been interrupted.

## Verify

- [ ] Every host sees the datastore, with the [expected number of paths](../../operations/runbooks/storage-path-validation.md)
- [ ] No device is `dead` or `not connected`
- [ ] All VMs work, tested by their owners
- [ ] Backups run again
- [ ] The cause is written down

## Prevent it

- Two separate paths, with separate switches
- Before you remove a LUN: move the VMs, **unmount** the datastore, **detach** the device on every host
- Decide how HA should react to APD and PDL, and write it down

## See also

- [Storage Path Validation Runbook](../../operations/runbooks/storage-path-validation.md)
- [VM inaccessible / HA failover](vm-inaccessible-ha-failover.md)
- [vSAN disk or component failure](vsan-disk-component-failure.md) for vSAN
- [Scenarios](index.md)
