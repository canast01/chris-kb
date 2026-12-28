---
tags:
  - scenarios
  - vmware
  - vsan
description: "The vSAN datastore is almost full: how to read the thresholds, what is safe to free up, and how to add capacity."
---
# vSAN Capacity Alarm

<div class="kb-summary">
vSAN is running out of space. Stop the growth, free space safely, then add capacity.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

vSAN needs free space for its own work. **Act before it is full:** a full vSAN is hard to repair, because even deleting and moving data needs space.

```d2
direction: down

a: "Capacity alarm"
b: "Any disk above 95%,\nor VMs paused?" {shape: diamond}
c: "Incident. Stop backups\nand new VMs. Open a case"
d: "What is growing?" {shape: diamond}
s: "Snapshots:\nclean up one by one"
v: "VMs nobody needs:\nask the owner, then remove"
n: "Normal growth"
e: "Move VMs away,\nor add capacity"

a -> b
b -> c: yes
b -> d: no
c -> e
d -> s
d -> v
d -> n
n -> e
```

## Step 1: How bad is it?

Open **Cluster → Monitor → vSAN → Capacity**, then **Skyline Health → Disk Capacity**.

| What you see | Meaning |
|---|---|
| Chart is **yellow** | Above the *host rebuild threshold*. If a host fails, vSAN may not be able to rebuild all data |
| Chart is **red** | Above the *operations threshold*. Rebalancing and policy changes may stop |
| A disk at **80 to 95%** | Warning ([KB 326890](https://knowledge.broadcom.com/external/article/326890)) |
| A disk **above 95%** | Error ([KB 326890](https://knowledge.broadcom.com/external/article/326890)) |
| A disk at **99%** | VMs with data on it can't write ([KB 326603](https://knowledge.broadcom.com/external/article/326603)) |

**Look at single disks too.** One full disk can stop VMs, even if the datastore still has free space ([KB 372112](https://knowledge.broadcom.com/external/article/372112)). On a host:

```bash
esxcli vsan debug disk overview
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

A resync uses extra space for a while. If one is running, wait for it before you judge the numbers.

## Step 2: Stop the growth

- Pause large copies, restores and new VMs
- Ask the backup team to pause jobs that create snapshots
- Don't put a host into maintenance mode. That can need more space

## Step 3: Free space safely

Start with **Capacity → Usage breakdown**. Then, in this order:

1. **Snapshots.** Find the large, old ones:

    ```powershell
    Get-VM | Get-Snapshot | Sort-Object SizeGB -Descending |
      Select-Object -First 20 VM, Name, Created, @{N='GB';E={[math]::Round($_.SizeGB,1)}}
    ```

    Remove them **one at a time**, after asking the owner and the backup team: [Snapshot Cleanup](../../operations/runbooks/snapshot-cleanup.md).

2. **VMs that nobody needs.** Ask the owner, then follow [VM Lifecycle](../../operations/runbooks/vm-lifecycle.md).
3. **Switch off VMs that aren't critical.** That frees the space of their swap files ([KB 372112](https://knowledge.broadcom.com/external/article/372112)).
4. **Move VMs** to another datastore: [Storage vMotion](storage-vmotion-datastore-migration.md).

!!! danger "Don't do this to save space"
    - **Don't delete "unassociated" objects** because they look unused. *Unassociated* doesn't mean unused. Check each one ([KB 326864](https://knowledge.broadcom.com/external/article/326864)).
    - **Don't change many VMs to another storage policy** at once. vSAN needs space for the old **and** the new copy during the change ([KB 392223](https://knowledge.broadcom.com/external/article/392223)).
    - **Don't reduce the number of copies** without the owner's OK and a good backup. One failed disk can then lose the data.

## Step 4: Add capacity

| Option | Good to know |
|---|---|
| More disks | Add the same to every host, so that the cluster stays balanced |
| Another host | Same hardware and version. Gives you compute as well |

Steps: [vSAN Capacity Review](../../operations/runbooks/vsan-capacity-check.md#step-5-add-capacity). On VxRail, use the VxRail procedure.

## Verify

- [ ] Used space is below the host rebuild threshold
- [ ] No disk is above 80%
- [ ] All objects are healthy, and nothing is resyncing
- [ ] Backups run again

## Prevent it

- Plan for 25 to 30% free space ([KB 392223](https://knowledge.broadcom.com/external/article/392223))
- Check the trend every month: [forecast](../../operations/runbooks/vsan-capacity-check.md#step-4-forecast)
- Add your own alarm **below** the host rebuild threshold
- Report old snapshots every week

Source for the thresholds: "Monitor vSAN Capacity" in the [vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf).

## See also

- [vSAN Capacity Review](../../operations/runbooks/vsan-capacity-check.md)
- [Datastore full](datastore-full-capacity-alarm.md) for other datastores
- [vSAN disk or component failure](vsan-disk-component-failure.md)
- [Scenarios](index.md)
