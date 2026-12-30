---
tags:
  - storage
  - runbook
description: "Storage runbooks: volume expansion, DR failover, backup, vSAN and migration, with the checks to do before any storage change."
---
# Storage — Runbooks

<div class="kb-summary">
Step-by-step storage runbooks, and what to check before any storage change.

*Applies to: Storage (several vendors). Each runbook lists its own versions*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="volume-expansion/"><strong>Volume Expansion</strong><span>Make a volume bigger, then the partition and the file system. Linux and Windows.</span></a>
<a class="kb-card" href="dr-failover-vmware-srm-snapmirror/"><strong>DR Failover: SRM and SnapMirror</strong><span>What to check before a failover or a move back, and when to stop.</span></a>
<a class="kb-card" href="flasharray-veeam-pure-protection/"><strong>FlashArray with Veeam and SafeMode</strong><span>Locked snapshots, Veeam backups and practice restores.</span></a>
<a class="kb-card" href="veeam-ontap-snapvault-integration/"><strong>Veeam with ONTAP SnapVault</strong><span>Veeam backups with NetApp snapshots and a second copy.</span></a>
<a class="kb-card" href="vsan-stretched-cluster-setup/"><strong>vSAN Stretched Cluster</strong><span>Set up and check one vSAN cluster across two sites and a witness.</span></a>
<a class="kb-card" href="vmware-vsan-to-ontap-migration/"><strong>vSAN to ONTAP NFS</strong><span>Move VMs from vSAN to a NetApp datastore.</span></a>
<a class="kb-card" href="nsxt-microsegmentation-ad-integration/"><strong>NSX Firewall Rules with Active Directory</strong><span>Plan rules for apps and for signed-in users, without locking yourself out.</span></a>
</div>

## Which One Do You Need?

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
f: "Something is broken" 
s: "Storage Troubleshooting"
c: "A planned change"
r: "Choose a runbook above"
d: "A site is down"
p: "Call the incident lead first.\nThen open the DR runbook"
q -> f
f -> s
q -> c
c -> r
q -> d
d -> p
```

| You want to | Go to |
|---|---|
| Find out why storage is slow | [Storage Latency](../troubleshooting/storage-latency/index.md) |
| Find out why replication stopped | [Replication Failures](../troubleshooting/replication-failures/index.md) |
| Fail over a different product | Its own page. Start at [Replication Failures](../troubleshooting/replication-failures/index.md#use-the-page-for-your-product) |
| Look up a bug | [Known Issues](../troubleshooting/known-issues.md) |

!!! danger "There's no general failover recipe"
    Older copies of this page had one. The right steps, and their order, **depend on the product**. The wrong order can lose data.

## Before Any Storage Change

1. Get approval, and tell the people who use the system.
2. Check that a recent backup **can be restored**.
3. Check the array's alerts. Fix those first.
4. Match the volume by its **serial number or WWN**, on the array and on the host. Names and `/dev/sd` letters aren't enough.
5. Decide when you'll stop, and how you'll undo the change.

## Give a Server a New Volume

The commands are different on each array, so use its Procedures page. The order is the same:

1. Check the free space on the array, and how fast it's filling up.
2. Create the volume with a clear name. Add it to the right snapshot and replication group.
3. Connect it to the right host or host group **only**. If two servers write to a normal file system, it gets damaged.
4. Rescan on the host, then check the size, serial number and number of paths.
5. **Make sure that the disk is new and empty** before you format it. Formatting erases it.
6. Mount it by UUID, restart if you can, and check that it comes back.
7. Write down the owner, the volume and the date.

These Linux commands only read:

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,WWN,MOUNTPOINT
sudo multipath -ll
```

## Verify

- [ ] All paths are active
- [ ] The app owner says that it works
- [ ] Snapshots, replication and backup include the volume

## See also

- [Storage Troubleshooting](../troubleshooting/index.md)
- [Storage Known Issues](../troubleshooting/known-issues.md)
- [Storage](../index.md)
