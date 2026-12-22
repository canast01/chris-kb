---
tags:
  - azure
  - disaster-recovery
description: "Azure Site Recovery replication health: what healthy, warning and critical mean, how old the copy is, the usual causes, and how to repair them."
---
# Replication Health

<div class="kb-summary">
The copy in the second region is only useful if it's up to date. Check this every day.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM"
m: "Mobility service"
c: "Cache storage"
d: "Copy"

vm -> m: "too many changes?"
m -> c: "port 443 open?"
c -> d: "how old?"
```

## Look

The vault → **Replicated items**. Look at three columns:

| Column | Good |
|---|---|
| Replication health | `Healthy` |
| Status | `Protected`. During the first copy: a percentage |
| Failover health | No errors. Says if a failover would work, for example whether there's enough quota |

Click on a server to see the **RPO**: how old the newest point is. A few minutes are normal.

| State | Meaning |
|---|---|
| Healthy | Everything is fine |
| Warning | It still works, but something will soon go wrong |
| Critical | **No new points.** The copy gets older every minute |

## All servers in one list

In **Resource Graph Explorer**:

```kusto
recoveryservicesresources
| where type == "microsoft.recoveryservices/vaults/replicationfabrics/replicationprotectioncontainers/replicationprotecteditems"
| project server = properties.friendlyName, health = properties.replicationHealth,
          state = properties.protectionState, testedLast = properties.lastSuccessfulTestFailoverTime
| order by tostring(health) asc
```

`testedLast` is empty? Then nobody has ever tested whether this server starts.

Which servers have **no** replication? Compare the list with your list of important servers. Site Recovery doesn't warn you about a server that was forgotten.

## Alerts

Azure makes alerts by itself for critical replication and an old copy. But nobody gets a message until you connect an action group: **Monitor** → **Alerts** → **Alert processing rules**.

## Causes and solutions

Click on the server → **Events** of the last 72 hours. There's the exact message.

| Message | Cause | Solution |
|---|---|---|
| Data change rate beyond supported limits | The disk is written faster than it can be copied | If only for a short time: wait. Otherwise a larger disk in the copy, or turn on again with *High Churn* |
| No crash consistent recovery point in the last 60 minutes (`153007`) | Too many changes, or the network to the storage account is slow | Look at the change rate. Allow `Storage` directly and not through a firewall in the office |
| No application consistent point (`153006`) | VSS on Windows, agent | `vssadmin list writers`, service *Azure Site Recovery VSS Provider* |
| Mobility service isn't up to date | Automatic updates are off | Turn them on in the vault |
| Kernel isn't supported | Linux got a new kernel before Site Recovery knew it | Start the older kernel, or update the Mobility service first |
| New disk isn't protected | You added a disk | Protect it, or dismiss the warning |

Things that shouldn't be copied, for example `tempdb` or page files: put them on their own disk, and exclude this disk **when you turn on** replication.

## Copy everything again

If a disk no longer matches, Site Recovery starts again by itself, or asks you for **Resynchronize**. During this time **the old points stay usable, but no new ones are made**. Do it at a quiet hour, not when a storm warning is out.

Don't turn off replication "to repair it". That deletes all points in the second region.

## Every month

- How old was the copy in the worst case? Is that allowed?
- Which servers were added or changed? Do size and network in the second region still fit?
- Is the quota still enough?

## Sources

- [Monitor Site Recovery](https://learn.microsoft.com/azure/site-recovery/site-recovery-monitor-and-troubleshoot)
- [Problems with replication](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-troubleshoot-replication)
- [Errors when turning it on](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-troubleshoot-errors)
- [High Churn](https://learn.microsoft.com/azure/site-recovery/concepts-azure-to-azure-high-churn-support)

## See also

- [Azure Site Recovery](../azure-site-recovery/index.md)
- [Failover](../failover/index.md)
