---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Back up and restore VMs on vSAN: what vSAN itself protects, how Veeam reads the data, vSAN snapshots, and restoring vCenter safely."
---
# vSAN — Backup & Restore

<div class="kb-summary">
Back up and restore VMs on vSAN: what vSAN protects by itself and what it does not, how backup software reads the data, and how to restore vCenter without breaking the cluster.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

**vSAN isn't a backup.** It keeps more than one copy of each block, so a broken disk or host loses nothing. But a deleted VM is gone from all copies. So is a VM that an attacker encrypts.

| Lost | What helps |
|---|---|
| A disk or host | vSAN itself |
| A deleted or damaged VM | Backup, or vSAN snapshots |
| vCenter | The vCenter file backup. The VMs go on running |
| The whole cluster | Backup **on other storage** |
| A site | A backup or copy at the other site. A stretched cluster helps too, but it also copies mistakes |

## Before you begin

- **Access:** *Read-only* in vCenter is enough to look. A restore needs the restore role in the backup software
- **Space:** a restore needs room for the VM **and its copies**. With RAID-1 that's twice its size
- **Health:** look at **Cluster → Monitor → vSAN → Skyline Health** first. Don't start while objects are being rebuilt, unless it's urgent
- **Approval:** a restore to the original place overwrites data. The owner must agree

## Backup with Veeam

!!! warning "There's no \"Direct NFS\" for vSAN"
    Older versions of this page recommended it. Veeam lists *direct storage access* as **not supported** for vSAN. These two ways work:

| Mode | How | When |
|---|---|---|
| **Virtual appliance** (HotAdd) | A backup proxy **VM** in the vSAN cluster attaches the disks | The normal choice |
| **Network** (NBD) | The ESX host sends the data over the network | Small sites, or when there's no proxy VM. Best with 10 Gb or more |

For *virtual appliance*:

1. Put the proxy VM on a host **of this vSAN cluster**.
2. **Its own disks must be on the vSAN datastore too.** Otherwise it doesn't work.
3. Big cluster, or a busy network? Use one proxy VM for each host. Veeam then chooses the one that has most of the data nearby.
4. Leave the mode on **Automatic**.

Sources: [Transport modes](https://helpcenter.veeam.com/docs/vbr/userguide/transport_modes.html), [vSAN rules](https://helpcenter.veeam.com/docs/vbr/userguide/virtual_appliance_mode_vsan.html). Commvault and others also read the data through vCenter. Use their own guide.

## vSAN Snapshots (ESA Only)

With the **Express Storage Architecture**, vSAN can make its own snapshots on a schedule: *vSAN data protection*. Version 9 has more names for it, for example *Protection and Recovery*.

- It needs an extra appliance, the *Snapshot Service*
- VMs are put in a **protection group**, with up to 10 schedules
- **Immutability mode** stops anyone from deleting the snapshots, also an administrator. **You can't turn it off again**
- A deleted VM can come back too

**Restore:** right-click the VM → **Snapshots → Snapshot Management**, choose one, then **Restore VM**. **It replaces the VM as it is now.** To only look inside, use **Clone VM**.

The snapshots are on the same disks as the VM. So they're fast, but **they don't replace a backup**.

Source: [Using vSAN data protection](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/using-vsan-data-protection.html).

## What Else to Save

| What | How |
|---|---|
| vCenter | Its own file backup, each day. See [vCenter backup](../../vcenter/operations/backup-restore.md) |
| **Key provider** | If vSAN or VMs are encrypted: **without the keys, the data is lost.** Back up the *Native Key Provider* to a file, and keep file and password apart |
| Storage policies | They're in the vCenter backup. Also keep a readable list |
| Stretched cluster | Write down the fault domains, the witness and its addresses |

A list of the policies, read-only, with PowerCLI:

```powershell
Get-SpbmStoragePolicy |
  Select-Object Name, Description, AnyOfRuleSets |
  Export-Csv vsan-policies.csv -NoTypeInformation
```

Source: [Back up a Native Key Provider](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/configuring-and-managing-vsphere-native-key-provider/back-up-a-vsphere-native-key-provider.html).

## Restore a VM

1. **Stop and think after an attack.** Talk to the security team first. Which restore point is clean?
2. Restore **to a new name**, without network. Then the original stays.
3. Choose the **vSAN storage policy** that the original had. Not every tool sets it by itself.
4. Start it, and let the owner check the data.
5. Turn the old VM off, connect the network of the new one, and change the name.

Only some files missing? Restore only those. The steps for both are in [Veeam — Backup and Restore](../../../../../backup/products/veeam/operations/backup-restore/index.md).

**Going back to a VM snapshot isn't a restore.** You lose everything since then. See [snapshots with PowerCLI](../../powercli/operations/procedures.md#remove-one-snapshot).

## Restore vCenter Without Breaking vSAN

The VMs run without vCenter. But when an **old** vCenter comes back, it can send the hosts an old list of cluster members. Then hosts may lose contact with each other.

1. Was a host added or removed since the backup? **Call support before you go on.**
2. On **every** vSAN host, tell it to ignore lists from vCenter:

    ```bash
    esxcfg-advcfg -s 1 /VSAN/IgnoreClusterMemberListUpdates
    ```

3. Restore vCenter. See [the steps](../../vcenter/operations/backup-restore.md#restore-vcenter).
4. Check that vCenter shows **all** hosts in the vSAN cluster, and that Skyline Health is good. On a host, `esxcli vsan cluster get` shows the number of members.
5. Then set it back, **on every host**:

    ```bash
    esxcfg-advcfg -s 0 /VSAN/IgnoreClusterMemberListUpdates
    esxcfg-advcfg -g /VSAN/IgnoreClusterMemberListUpdates
    ```

**Don't forget step 5.** A host that stays on 1 doesn't hear about new hosts. That can split the cluster later.

Sources: [KB 392235](https://knowledge.broadcom.com/external/article/392235), [KB 317830](https://knowledge.broadcom.com/external/article/317830). No backup of vCenter at all? [KB 326849](https://knowledge.broadcom.com/external/article/326849) explains how to move the cluster to a new one.

## Backup Problems

| Problem | Check |
|---|---|
| The proxy doesn't use HotAdd | Is the proxy on a host of this cluster, **with its own disks on vSAN**? |
| Each backup reads the whole disk | Changed block tracking (CBT) is broken. See below |
| A snapshot stays after the backup | Is the disk still attached to the proxy VM? Detach it there, **don't delete it** |
| Backup makes the cluster slow | Fewer VMs at a time, or more proxies |

**Reset CBT** only if the backup vendor or the log says so. Broadcom's way needs the VM turned off and without snapshots, and the next backup reads everything. Steps: [KB 339974](https://knowledge.broadcom.com/external/article/339974).

## A Failed Disk or Disk Group

That's a **repair**, not a restore. vSAN rebuilds the data from the other copies. **Don't remove a disk group by hand** because something looks wrong. Start here: [vSAN — Common Issues](../troubleshooting/common-issues.md).

## Verify

- [ ] The last backup of each important VM is good
- [ ] Someone restored a VM this month, and wrote down the time
- [ ] The backup is on **other storage**, and one copy can't be changed
- [ ] The key backup and its password were found by someone else, too
- [ ] `IgnoreClusterMemberListUpdates` is **0** on every host

Nothing here was run on a production system.

## See also

- [vSAN — Procedures](procedures.md)
- [vSAN — Common Issues](../troubleshooting/common-issues.md)
- [vSAN — Health Checks](health-checks.md)
