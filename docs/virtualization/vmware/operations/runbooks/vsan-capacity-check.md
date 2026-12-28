---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "How to review vSAN capacity, read the thresholds, forecast growth and decide when to expand."
---
# vSAN Capacity Review Runbook

<div class="kb-summary">
Check how full vSAN is, how fast it grows, and when you need more. The review changes nothing.

*Applies to: vSAN 8.0, checked against the 8.0 manual*
</div>

vSAN needs free space **for itself**: to move data, to change policies, and to rebuild after a failure. Full is full long before 100%.

```d2
direction: right

u: "Your data\nall copies"
f: "Free for growth"
h: "Host rebuild:\none host can fail"
o: "Operations:\nvSAN's own work"

u -> f -> h -> o: "fills up this way"
```

## Before you begin

- **Access:** read access to vCenter is enough
- **Wait** until no resync is running. It uses extra space for a while

## Step 1: Read the thresholds

Open **Cluster → Monitor → vSAN → Capacity**.

| Marker | If you go above it |
|---|---|
| **Host rebuild threshold** | After a host failure, vSAN may not be able to rebuild all data. Chart turns **yellow** |
| **Operations threshold** | Rebalancing and policy changes may stop working. Chart turns **red** |

- Any single disk that reaches **80%** starts an automatic rebalance.
- Broadcom advises keeping about **30%** free ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)).
- With *reserved capacity* switched on, vSAN blocks new VMs before it's too late. It isn't available for stretched clusters, clusters with fault domains, or fewer than four hosts.

Note the numbers: total, used, free and both thresholds.

## Step 2: Check the health

```bash
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

Objects that aren't healthy need space to rebuild. Fix them before you plan: [vSAN Degraded Objects](vsan-degraded-objects.md).

## Step 3: What uses the space?

- **Usage breakdown** on the same page: VMs, snapshots, file shares, overhead
- **Old snapshots:** [Snapshot Cleanup](snapshot-cleanup.md)
- **Storage policies:** two copies need twice the space. RAID-5/6 needs less
- **VMs that nobody needs:** [VM Lifecycle](vm-lifecycle.md)

!!! danger "Don't delete files that look unused"
    A disk without a VM can belong to a backup, a replica, a container volume or a template. Check with the owners and with support first. Deleted vSAN objects can't be brought back.

## Step 4: Forecast

Open **Capacity History**, and compare today with a month ago.

```text
Example, with invented numbers
Used today              12.9 TB
Used a month ago        10.9 TB   -> grows 2.0 TB per month
Host rebuild threshold  16.0 TB
Time left               (16.0 - 12.9) / 2.0 = about 1.5 months
```

Compare the time left with how long it takes to **order, deliver and install** hardware.

## Step 5: Add capacity

| Option | How |
|---|---|
| Add disks | Same type in every host. Then **Configure → vSAN → Disk Management**, select the disk group, **Add Disks** |
| Add a host | Same hardware and version. Add it to the cluster, then claim its disks |

Check every part in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/). On VxRail, use the VxRail procedure. This is a change, so plan a window.

## Alarms

vSAN has default alarms. You can't change or delete them, but you can add your own under **Configure → Alarm Definitions**. Set yours **below** the host rebuild threshold.

## Verify

- [ ] Numbers and date are written down
- [ ] Used space is below the host rebuild threshold
- [ ] The time left is longer than your delivery time, or an order is raised

## See also

- [Scenario: vSAN capacity alarm](../../topics/scenarios/vsan-capacity-alarm.md)
- [vSAN procedures](../../products/vsan/operations/procedures.md)
- [Runbooks](index.md)
