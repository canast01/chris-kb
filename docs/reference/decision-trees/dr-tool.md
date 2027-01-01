---
tags:
  - disaster-recovery
  - vmware
  - decision-tree
description: "Choose between storage replication, vSphere Replication and restore from backup for disaster recovery, by how much data and time you can lose."
---
# DR Tool Selection Decision Tree

<div class="kb-summary">
Which tool brings your VMs back at another site? It depends on how much data, and how much time, you can lose.

*Applies to: VMware Live Site Recovery 9.x / Site Recovery Manager 8.8, vSphere Replication*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "How much data\nmay you lose?" {shape: diamond}
a: "Synchronous\nstorage replication"
r: "vSphere Replication,\nor storage replication"
k: "Restore from\nbackup"
s: "Many VMs? Add\nLive Site Recovery"
q -> a: "nothing"
q -> r: "minutes"
q -> k: "a day"
a -> s
r -> s
```

## Two Different Jobs

People often mix these up:

- **Copying the data** to the other site: storage replication, vSphere Replication or a backup copy
- **Starting the VMs there** in the right order, with the right network: **Live Site Recovery** (formerly Site Recovery Manager, SRM). It doesn't copy data itself

## Compare

| | Storage replication | vSphere Replication | Restore from backup |
|---|---|---|---|
| Data you can lose | None if synchronous, otherwise minutes or more | 1 minute to 24 hours, as you set it | Since the last backup, often a day |
| Works per | Volume or datastore | VM | VM |
| Same storage at both sites? | Normally the same maker | No | No |
| Time until VMs run | Short with Live Site Recovery | Short with Live Site Recovery, longer by hand | Depends on the amount of data. **Measure it** |
| Protects against ransomware? | No, damage is copied | Hardly | **Yes,** if a copy can't be changed |

**You always need the backup too.** Replication also copies mistakes.

## Rules

- vSphere Replication can go down to **1 minute**. Less than 5 minutes needs a subscription for Live Recovery or Site Recovery Manager ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-the-recovery-point-objective-affects-replication-scheduling.html))
- Storage replication with Live Site Recovery needs a *Storage Replication Adapter* (SRA) from the storage maker
- **Don't use vSphere Replication for a VM on a datastore that the array already replicates** ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/replicating-virtual-machines/using-array-based-replication-and-vsphere-replication-with-srm.html))
- Virtual Volumes are deprecated from vSphere 9.0. Don't build something new on them
- **A plan that nobody has tested isn't a plan.** Test it at least twice a year

## See also

- [How much can you lose? Storage choices](index.md#storage-that-loses-nothing)
- [Site Recovery Manager](../../virtualization/vmware/products/srm/index.md)
- [vSphere Replication](../../virtualization/vmware/products/vsphere-replication/index.md)
- [Decision trees](index.md)
