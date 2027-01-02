---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Replace a failed vSAN disk, add disks, add a host, and remove a host for good."
---
# vSAN — Disks and Hosts

<div class="kb-summary">
Replace a failed disk, add disks or a host, and remove a host without losing data.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

!!! danger "The wrong disk can cost you data"
    Before you remove anything: **no object is inaccessible**, a second person has checked the host and the disk, and there is a backup. Not sure? Leave the disk in and ask Broadcom support.

## Before you begin

- **Access:** rights on the cluster and its hosts
- **Which design?** Cluster → Configure → vSAN → **Disk Management**. With *disk groups* it's the Original Storage Architecture (**OSA**). With one *storage pool* per host it's the Express Storage Architecture (**ESA**)
- **Hardware:** the new disk or host is in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/), with that firmware
- **VxRail:** use the VxRail plug-in instead

## Replace a Failed Disk

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Any object\ninaccessible?" {shape: diamond}
s: "Stop.\nSupport case"
w: "Wait until the\nrepair has finished"
p: "Find the disk,\nrun the pre-check"
r: "Remove it in vSAN"
x: "Replace the disk"
n: "Add the new one"
a -> s: "yes"
a -> w: "no"
w -> p
p -> r
r -> x
x -> n
```

### 1. Is the data safe?

```bash
# Look only. Run on one host of the cluster
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

When a disk reports that it's broken, vSAN starts to copy the data elsewhere **at once**. Wait until that is done. If it can't finish because there is no space or no spare host, ask support.

### 2. How much must come out?

| Failed disk | What you remove |
|---|---|
| **ESA**, any disk | Only this disk |
| **OSA**, capacity disk | Only this disk |
| **OSA**, capacity disk, *deduplication on* | The **whole disk group** |
| **OSA**, cache disk | The **whole disk group** |

### 3. Find the right disk

```bash
# Look only. A dead disk shows as "Unknown" or has no display name
esxcli vsan storage list
esxcli vsan debug disk list
```

Write down the **host, device name, serial number and slot**. Compare them with the server's own hardware log. To light up the slot: Disk Management → select the disk → **Turn on LED**.

### 4. Remove it from vSAN, before you pull it out

1. Cluster → Configure → vSAN → **Disk Management** → the host → **View Disks**.
2. Select the disk, or the disk group. Select **Remove**.
3. Choose **Full data migration** if the disk still works.
4. Select **Go To Pre-Check** and read the result. Continue only if **no object becomes inaccessible**.
5. Select **Remove**.

A completely dead disk can't give its data away, so *Full data migration* may fail. Then the only choice left is *No data migration*. It's safe **only** when step 1 shows that all objects are healthy again. If not, ask support.

!!! warning "The command line doesn't protect you"
    `esxcli vsan storage remove` uses `noAction` when you don't set `-m`: it moves **no** data first. With a cache disk, it removes the whole disk group. Use the vSphere Client.

### 5. Put in the new disk

1. Replace it in the slot you wrote down. Check the slot twice.
2. If the host doesn't see it: Storage → Storage Adapters → **Rescan Storage**.
3. Add it in Disk Management:

| Case | Do this |
|---|---|
| **ESA** | **Claim Unused Disks**. With *vSAN Managed Disk Claim*, it happens by itself |
| **OSA**, one capacity disk | Select the disk group → **Add Disks** |
| **OSA**, whole group | **Create Disk Group**: one cache disk, and all capacity disks at once |

A used disk may still hold old partitions. vSAN won't take it until it's erased. **Erasing deletes everything on it**, so check the serial number again.

Sources: [capacity disk](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/replacing-existing-hardware-components-in-vsan-cluster/replace-a-capacity-device-in-vsan-cluster.html), [cache disk](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/replacing-existing-hardware-components-in-vsan-cluster/replace-a-flash-caching-device-in-vsan-cluster.html), [ESA disk](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/replacing-existing-hardware-components-in-vsan-cluster/replace-a-storage-pool-device-in-vsan-esa-cluster.html), [KB 327048](https://knowledge.broadcom.com/external/article/327048).

## Add Disks for More Space

- Add the **same** disks to **every** host. An uneven cluster fills up unevenly
- **OSA:** more capacity disks without more cache can break the supported ratio. A whole new disk group is often better, above all with deduplication
- Then use step 5 above, and check *vSAN Disk Balance* in Skyline Health

## Add a Host

1. Same hardware as the others, and the **same ESX version**.
2. Set its management network, DNS and **time (NTP)**.
3. Right-click the cluster → **Add Hosts**.
4. Give it a VMkernel adapter with **vSAN** turned on, in the same network and with the same MTU as the others.
5. Claim its disks, as in step 5 above.
6. With fault domains: put it in the [right rack](stretched-and-two-node.md#fault-domains-for-racks).

```bash
# On the new host: is it in the cluster, and does it see every other host?
esxcli vsan cluster get
esxcli vsan cluster unicastagent list
```

### Spread the data over the new host

vSAN evens out the disks by itself when they differ by more than **30%**. After a new host you can use a lower value for a while: Configure → vSAN → Services → **Advanced Options → Automatic Rebalance**. Do it in quiet hours, and set it back to 30 afterwards ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/monitor-the-vsan-cluster/about-vsan-cluster-rebalancing/configure-automatic-rebalance-in-vsan-cluster.html)).

## Remove a Host for Good

**Is the cluster still big enough without it?** Check your [policies](storage-policies.md#which-policy-needs-how-many-hosts) first. A four-host cluster with RAID-5 on OSA can't lose one.

1. All objects are healthy, nothing is resyncing, and there are good backups.
2. Run **Monitor → vSAN → Data Migration Pre-check** for the host, with *Full data migration*. No object may lose copies or become inaccessible.
3. Put the host in maintenance mode with **Full data migration**. Wait until the task **and** the resync have finished.
4. Disk Management → the host → **View Disks**. Remove its disk groups (OSA) or its disks (ESA).
5. Drag the host **out of the cluster**.
6. On each remaining host, check that the old vSAN address is gone: `esxcli vsan cluster unicastagent list`. Is it still there? See the KB.
7. Shut the host down.

Don't skip step 4 or 5. Leftovers can disturb the cluster later. Source: [KB 326861](https://knowledge.broadcom.com/external/article/326861).

## Verify

- [ ] Every disk is in Disk Management, without errors
- [ ] All objects are healthy, and nothing is resyncing
- [ ] Skyline Health is green, *vSAN Disk Balance* too
- [ ] Automatic Rebalance is back at 30%

## See also

- [A vSAN disk has failed](../../../topics/scenarios/vsan-disk-component-failure.md)
- [Procedures](procedures.md)
- [Degraded objects](../../../operations/runbooks/vsan-degraded-objects.md)
- [Component states](../architecture/component-states.md)
