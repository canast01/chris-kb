---
tags:
  - scenarios
  - vmware
  - vsan
description: "A vSAN disk has failed: check the risk, find the right disk, and replace it without losing data."
---
# vSAN Disk or Component Failure

<div class="kb-summary">
A disk in the vSAN cluster has failed. Check that the data is safe, then replace the right disk.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

vSAN usually rebuilds the data by itself. Your job is to **not make it worse**, and to replace the right disk.

```d2
direction: down

a: "vSAN disk alarm"
b: "Any object\ninaccessible?" {shape: diamond}
c: "Stop. Support case.\nChange nothing"
d: "Wait for the rebuild"
e: "Cache disk, or\ndeduplication on?" {shape: diamond}
f: "Remove the whole\ndisk group"
g: "Remove only\nthis disk"
h: "Replace the disk,\nadd it to vSAN again"

a -> b
b -> c: yes
b -> d: no
d -> e
e -> f: yes
e -> g: no
f -> h
g -> h
```

## Step 1: Is the data safe?

```bash
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

| Result | Do this |
|---|---|
| `inaccessible` above 0 | **Stop.** Open a support case. Don't remove or restart anything |
| `reduced-availability...` above 0 | The VMs work, but with fewer copies. **Another failure can lose data** |
| Only `healthy` | The data is safe. Continue |

Until everything is healthy: no maintenance mode, no restarts and no other disk work in this cluster.

## Step 2: Degraded or absent?

| State | Meaning | vSAN rebuilds |
|---|---|---|
| **Degraded** | The disk or controller has failed for good | At once |
| **Absent** | Something is gone, but may come back: a pulled disk, a host, the network | After 60 minutes |

Source: "Failure States of Components" in the [vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf).

If many components are absent, the cause is probably a **host or the network**, not a disk: [host disconnected](esxi-host-disconnected.md).

## Step 3: Find the right disk

In **Skyline Health → Physical disk → Operation health**, or on the host:

```bash
esxcli vsan storage list
esxcli vsan debug disk list
```

Then check the disk itself ([KB 391710](https://knowledge.broadcom.com/external/article/391710)):

```bash
localcli storage core device smart get -d <device-id>
```

Write down the **device name, serial number, host and slot**. Compare them with the server's own hardware log. If the disk looks healthy there, check the controller, its driver and its firmware first.

## Step 4: How much must be removed?

This table is for the **Original Storage Architecture** (OSA), with disk groups ([KB 326859](https://knowledge.broadcom.com/external/article/326859)):

| Failed | Deduplication off | Deduplication on |
|---|---|---|
| Capacity disk | Only this disk | The **whole disk group** |
| Cache disk | The **whole disk group** | The **whole disk group** |

The **Express Storage Architecture** (ESA) has no disk groups and no cache disk.

## Step 5: Replace it

1. Wait until the rebuild has finished. If it can't finish because there is no space or no spare host, ask support before you go on.
2. **Configure → vSAN → Disk Management**, select the host and the disk or disk group. Run **Go To Pre-Check** to see what the removal would do.
3. **Remove** it from vSAN **before** you pull it out. If the disk still works, choose *Full data migration*.
4. Replace the disk. Check the slot twice.
5. Add the new disk to vSAN: [step by step](../../products/vsan/operations/procedures.md#replace-a-failed-capacity-disk).

!!! danger "Removing the wrong disk can lose data"
    Broadcom warns about this for the `esxcli vsan storage remove` command. With `-m noAction`, vSAN deletes the disk group **without** moving its data first. Use it only with support.

**On VxRail**, use the disk replacement in the VxRail plug-in, not these steps.

## Verify

- [ ] The new disk is in Disk Management, without errors
- [ ] All objects are healthy, and nothing is resyncing
- [ ] Skyline Health has no red results. Select **Retest**
- [ ] The disk alarm is gone in the server's hardware log too

## See also

- [vSAN Degraded Objects](../../operations/runbooks/vsan-degraded-objects.md)
- [vSAN capacity alarm](vsan-capacity-alarm.md)
- [Collecting Evidence](../../operations/runbooks/evidence-collection.md)
- [Scenarios](index.md)
