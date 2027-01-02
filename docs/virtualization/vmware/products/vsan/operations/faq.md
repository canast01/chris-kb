---
tags:
  - operations
  - vmware
  - vsan
description: "Short answers about vSAN: versions, policies, updates, disks, slow storage and backups."
---
# vSAN — Questions

<div class="kb-summary">
Short answers to common vSAN questions, with links to the steps.

*Applies to: vSAN 9.x (VCF/VVF 9) and vSAN 8.0 U3 (support ends 2027-10-11)*
</div>

## Versions

**Q: Which vSAN version do I have?**

vSAN is part of ESXi, so it's the version of your hosts: `esxcli system version get`. All hosts in a cluster should have the same one. See the [release notes](../release-notes.md).

**Q: What's the difference between OSA and ESA?**

OSA is the older design, with disk groups and a cache disk. ESA is the newer one for fast NVMe disks, without disk groups. You can't change a cluster from one to the other. You need a new cluster, and move the virtual machines.

## Storage Policies

**Q: How many hosts do I need?**

| Protection | OSA | ESA | Space for 100 GB |
|---|---|---|---|
| One failure, RAID-1 | 3 hosts | 3 | 200 GB |
| One failure, RAID-5 | 4 hosts | 3 | OSA 133 GB, ESA 125 or 150 GB |
| Two failures, RAID-1 | 5 hosts | 5 | 300 GB |
| Two failures, RAID-6 | 6 hosts | 6 | 150 GB |

Plan **one host more** than the minimum. Then vSAN can repair itself while a host is broken.

**Q: Does it take effect at once if I change a policy?**

vSAN starts to rebuild the objects, which can take hours and needs free space. Change one virtual machine first, then the others in groups.

## Daily Work

**Q: How do I update the hosts without downtime?**

Use Lifecycle Manager, one host at a time. Wait until the resync is finished before the next one. See [Install & Upgrade](install-upgrade.md).

**Q: How do I add a disk?**

*Cluster → Configure → vSAN → Disk Management*. With OSA you make a disk group, or add to one. With ESA you just claim the disk. See [Disks and Hosts](disks-and-hosts.md).

**Q: A disk failed. What now?**

vSAN rebuilds the missing data on other disks, if there's enough space. Check that the resync is running, then replace the disk:

```bash
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

**Q: Storage is slow. Where do I look first?**

1. Is a resync running? See the command above.
2. Is the health page green, above all the network?
3. *Cluster → Monitor → vSAN → Performance*: is it one virtual machine, one host or all of them?

Then see [Diagnostics](../troubleshooting/diagnostics.md).

**Q: The performance service has a warning. Is my data in danger?**

No. It only collects numbers. Turn it on again under *cluster → Configure → vSAN → Services*.

## Backup

**Q: Is vSAN a backup?**

No. It protects against broken disks and hosts. It doesn't help if someone deletes or encrypts the data. Use a backup tool that stores its copies **outside** this cluster.

**Q: What else should I save?**

The vCenter backup holds your storage policies. If you use encryption, also save the [key provider](../../vcenter/security/encryption.md#save-the-native-key-provider). You don't need a backup of the witness: deploy a new one.

## See also

- [vSAN — Operations](index.md)
- [vSAN — Troubleshooting](../troubleshooting/index.md)
