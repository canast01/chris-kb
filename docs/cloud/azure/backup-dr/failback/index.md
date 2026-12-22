---
tags:
  - azure
  - disaster-recovery
description: "Azure Site Recovery failback: re-protect, wait until everything is copied, move back in a maintenance window without losing data, and turn on protection again."
---
# Failback

<div class="kb-summary">
Failback means: going back to the first region after a failover. It's a planned move, so take your time.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Runs in\nregion 2"
b: "Re-protect:\n2 copies to 1"
c: "Maintenance\nwindow"
d: "Failover\n2 to 1"
e: "Re-protect:\n1 copies to 2"

a -> b -> c -> d -> e
```

## Must we go back at all?

If everything works in the second region, there's no hurry. Go back if the first region is closer to the users, cheaper, or has something that's missing in the second. Wait until Microsoft says that the problem is **solved**, and a few days longer.

## 1. Copy in the other direction

The VM → **Disaster recovery** → **Re-protect**.

- Check the target settings: group, network, availability.
- If the old disks still exist, only the differences are copied. That can still take hours.
- From now on, **changes flow from 2 to 1**. The old data in region 1 is overwritten. Does somebody still need anything from there, for example entries from the last minutes before the failure? Then make a [snapshot](../../storage/disk-snapshots/index.md) of the old disks **first**.

Wait until all servers show `Protected` and `Healthy`: [Replication Health](../replication-health/index.md).

## 2. Test

Do a **test failover** to region 1. Things may have changed there: networks, firewall, quota, keys.

## 3. Go back

Choose a maintenance window. Before:

- All servers `Healthy`, copy only a few minutes old
- Test was successful
- Users know about it
- TTL of the DNS names was set to 300 seconds the day before
- Backup of the databases is ready
- Until when do we stop, if it doesn't work?

Then:

1. Stop the applications, so that nobody writes any more.
2. The plan → **Failover**, direction from 2 to 1, point **Latest**, and **Shut down machine before beginning failover**. Nothing is lost this way.
3. Change DNS, firewall and interfaces back.
4. Check with the same list as at the [failover](../failover/index.md#check).
5. **Commit**.

If it doesn't work: don't commit, start the servers in region 2 again, and look for the cause without pressure.

## 4. Protect again

Choose **Re-protect** once more, now from 1 to 2. **This step is often forgotten.** Without it, there's no copy for the next disaster.

With managed disks, Site Recovery then removes the servers in region 2 by itself. Don't delete them by hand.

## Afterwards

- Does backup run for the servers in region 1 again? Look at the date of the last backup.
- Are there leftovers in region 2 that cost money? Look for disks without a server.
- Write down: What took longer than planned? What was missing? Change the plan now, while everybody still remembers.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Re-protect isn't offered | Failover wasn't committed | Commit first |
| Re-protect fails | Old VM or its group is gone or locked | Choose another group, remove the lock |
| Everything is copied again | Old disks are gone | Takes longer. Plan for it |
| Extension error | VM agent in region 2 doesn't work | Repair the agent |

## Sources

- [Re-protect](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-how-to-reprotect)
- [Failback](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-tutorial-failback)

## See also

- [Failover](../failover/index.md)
- [Replication Health](../replication-health/index.md)
