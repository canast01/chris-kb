---
tags:
  - pure-storage
  - flasharray
  - veeam
  - safemode
  - backup
  - ransomware-protection
  - runbook
description: "Protect VMs on Everpure (Pure Storage) FlashArray: protection groups, SafeMode, Veeam backup from storage snapshots, and tested restores."
---
# FlashArray Snapshots with Veeam and SafeMode

<div class="kb-summary">
Protect VMs on FlashArray with locked snapshots and Veeam backups, then prove that you can restore them.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity 6.3 or later · Veeam Backup & Replication 12.3 and 13*
</div>

!!! danger "Older copies of this page don't work"
    They used a command called `pureprotection`. It isn't in the Pure documents we read: the real one is `purepgroup`. The step for daily snapshots changed **replication** instead. If someone followed it, check that your snapshots really exist.

!!! note "What was checked"
    The facts come from published excerpts of Everpure's and Veeam's guides, read in December 2026. Pure Storage is now called **Everpure**. The full Purity guide needs a support login, so the commands come from the public 5.3 guide and other public Everpure pages. **Nothing was run on a real array.** Check each command with its `-h` help first.

## What Protects You From What

```d2
direction: right
vm: "VMs on\nFlashArray"
s: "Array snapshots\nlocked by SafeMode"
b: "Veeam backup\non other storage"
c: "Second copy\nat another site"
vm -> s: "minutes to restore"
vm -> b: "through a\nstorage snapshot"
b -> c
```

| Problem | Array snapshot | Veeam backup | Second copy |
|---|---|---|---|
| Deleted file or broken update | Yes | Yes | Yes |
| Ransomware in the VMs | Yes, with SafeMode | Yes, if immutable | Yes, if immutable |
| The array is lost | **No** | Yes, if it's on other storage | Yes |
| The site is lost | **No** | Only if it's at another site | Yes |

**A snapshot on the same array isn't a backup.** You need both.

!!! warning "Veeam can't lock FlashArray snapshots"
    Veeam's table shows [no snapshot immutability for FlashArray](https://helpcenter.veeam.com/docs/vbr/userguide/supported_features.html). The lock has to come from **SafeMode on the array**.

## Before you begin

- **Access:** an array admin, a Veeam Backup Administrator, and someone who can change vCenter
- **Purity:** 6.3 or later for the Veeam plug-in
- **Veeam:** 12.3 or later on Windows for plug-in 2.2.331. For other setups, check [KB4129](https://www.veeam.com/kb4129)
- **Time and space:** SafeMode snapshots can't be deleted early to free space. Check the free space and how fast your data changes **first**
- **Accounts:** make a separate array account for Veeam. Don't use `pureuser`

Backup from storage snapshots [doesn't work](https://helpcenter.veeam.com/docs/vbr/userguide/storage_limitations_general.html) for VMs on vVol datastores, encrypted VMs or VM templates. Virtual RDM disks are skipped.

## 1. Make a Protection Group

A protection group takes snapshots of several volumes at the same moment.

```bash
purepgroup create --vollist <vol1>,<vol2> <pgroup>

# A snapshot every hour. Keep all of them for 1 day, then 4 a day for 7 more days
purepgroup schedule --snap-frequency 1h <pgroup>
purepgroup retain --all-for 1d --per-day 4 --days 7 <pgroup>
purepgroup enable --snap <pgroup>

# Check the settings
purepgroup list --schedule <pgroup>
purepgroup list --retention <pgroup>
```

- `--snap-frequency` is for snapshots on this array. `--replicate-frequency` is for copies to another array. **Don't mix them up**
- Put **volumes** in the group, not hosts or host groups. SafeMode [won't lock a group](https://www.everpuredata.com/content/dam/pdf/en/reference-architectures/ra-veeam-pure-storage-security-blueprint.pdf) that has hosts in it
- The numbers above are only an example. Agree on yours with the data owners

Source: [FlashArray user guide](https://support-be.purestorage.com/bundle/PurityFA_5.3.7_FlashArray_UserGuide/raw/resource/enus/PurityFA_5.3.7_FlashArray_UserGuide.pdf).

**Wait for the first snapshot, then check that it's there:**

```bash
purevol list --snap <vol1>
```

## 2. Lock It With SafeMode

!!! danger "You can't undo this yourself"
    Once a group is locked (**ratcheted**), you can make its protection stronger, but not weaker. Unlocking it needs Everpure support and approval from more than one person. Get the schedule and retention right **first**.

1. Check that the group holds the right volumes, and that the array has room for all the snapshots.
2. Get approval from the storage, backup and security owners.
3. In the array's web page, open **Protection → Protection Groups**, and select the group.
4. In the **SafeMode** box, select **Edit**. Turn on the lock so that it says **Ratcheted**, then save.
5. Check that the group's **Retention Lock** column says ratcheted.

You [don't need support to turn it on](https://blog.everpuredata.com/perspectives/flasharray-backup-best-practices) for a protection group. You do need them to turn it off, or to change SafeMode for the whole array.

**Then check the eradication timer.** This is how long a deleted item can still be brought back. Everpure says the [default is 8 days, it recommends 14, and the usual maximum is 30](https://blog.everpuredata.com/products/enhanced-safemode-management). Older arrays may still have 24 hours, so look at yours.

!!! danger "Don't test the lock by deleting a real snapshot"
    If it isn't locked, you lose the snapshot. Check the setting instead. If you must test, use a new group with an empty test volume.

## 3. Connect Veeam

1. Install the FlashArray plug-in from [KB4129](https://www.veeam.com/kb4129) on the backup server.
2. Get at least one [backup proxy](https://helpcenter.veeam.com/docs/vbr/userguide/storage_configure_proxy.html) ready:
    - Its transport mode is **Automatic selection** or **Direct storage access**
    - It can reach the array over iSCSI or Fibre Channel, and it's registered on the array
    - For iSCSI, the proxy's own iSCSI initiator is turned on
    - For Fibre Channel, it's zoned, and Veeam recommends a physical machine
3. In Veeam, open [**Storage Infrastructure → Add Storage**](https://helpcenter.veeam.com/docs/vbr/userguide/usapi_add_launch_web.html), and choose FlashArray.
4. Enter the array's name and the separate Veeam account. Check the certificate before you accept it.
5. Limit it to the volumes you need, choose the proxies, and finish.
6. Check that Veeam lists the right volumes.

## 4. Set Up the Backup Job

1. Create a normal VMware backup job, or edit one.
2. Save the backups on **different storage** from the VMs. Use an immutable place, such as a [hardened repository](https://helpcenter.veeam.com/docs/vbr/userguide/hardened_repository.html).
3. At the **Storage** step, open **Advanced → Integration**. Check that [**Enable backup from storage snapshots**](https://helpcenter.veeam.com/docs/vbr/userguide/backup_job_advanced_integration_vm.html) is ticked. It's on by default.
4. Turn on **Failover to standard backup**. Then a VM still gets a backup if the storage snapshot fails. Veeam [suggests watching for this](https://bp.veeam.com/vbr/Support/S_Vmware/storage_integration.html), because it adds load.
5. For databases and mail servers, turn on **application-aware processing**. Without it, a restore is like starting after a power cut.
6. Add a second copy at another site.
7. Run the job once, and **read its log**. Check that it really used storage snapshots.

Step by step: [Veeam Procedures](../../backup/products/veeam/operations/procedures/index.md).

## 5. Practise a Restore

**Do this before you rely on it**, then a few times a year.

### From Veeam

Use [Instant Recovery](../../backup/products/veeam/operations/backup-restore/index.md) with a new VM name, and **leave its network off**. Two copies of the same server on one network can damage data.

Veeam can also restore from a snapshot on the array. It works on a [copy of the snapshot](https://helpcenter.veeam.com/docs/vbr/userguide/restore_storage_snapshots_hiw_hp.html), so the snapshot itself doesn't change. For snapshots that Veeam didn't make, it can only restore disks on the same datastore as the VM's settings file.

### From an Array Snapshot

This makes a **new** volume, and leaves the original alone.

```bash
# On the array
purevol list --snap <vol1>
purevol copy <pgroup>.<snapshot>.<vol1> <vol1>-restore
purevol connect --host <test_host> <vol1>-restore
```

!!! danger "Never use --overwrite here"
    It replaces the data on a live volume. Always copy to a **new** name, and check that name twice.

ESXi sees the new volume as a copy of a datastore. It needs a new signature before you can use it next to the original:

```bash
# On the test host
esxcli storage core adapter rescan --all
esxcli storage vmfs snapshot list
esxcli storage vmfs snapshot resignature -l <datastore_name>
```

Only do this to the **copy**. If the list shows anything you don't expect, stop. Read [KB 323142](https://knowledge.broadcom.com/external/article/323142) first.

Then register the VM under a new name, disconnect its network, start it and check the data. Afterwards, remove the test VM, unmount the test datastore, and disconnect the test volume. **Check the name before you delete anything.**

### Write Down the Times

| What to record | Your result |
|---|---|
| How old the data was | |
| Time until the VM worked | |
| Time until the app owner said it was right | |

Use **your own** numbers for your recovery targets. Older copies of this page listed times that had no source.

## After an Attack

1. **Don't restore yet.** Call the security team, and keep the evidence.
2. Tell Everpure and Veeam support. Ask them how to keep your snapshots from expiring.
3. Don't delete snapshots, volumes or backups, even infected ones.
4. Find a copy from **before** the attack. The newest one may already be damaged.
5. Restore to a separate network, scan it, and have the owner check it.

## If Storage Snapshots Stop Working

Your backups matter more than the integration.

1. Check that the job failed over to a standard backup. If it didn't, untick **Enable backup from storage snapshots** in that job for now.
2. Run the job, and check that you have a good backup.
3. Then look for the cause:

| Problem | First thing to check |
|---|---|
| Veeam can't see the volumes | The plug-in version, the account and the network |
| No suitable proxy | Its transport mode, its host entry on the array, and zoning or iSCSI |
| One VM is always skipped | vVols, encryption, a template or a virtual RDM |
| The job starts slowly | Old VMware snapshots on the VM |

**Don't turn off the protection group** to fix a backup job. They're separate.

## Verify

- [ ] New snapshots appear on time
- [ ] The group's retention lock says ratcheted, and the timer is what you agreed on
- [ ] The backups are on other storage, and are immutable
- [ ] The job's log shows that it used storage snapshots
- [ ] A test restore worked, and the app owner agreed

## See also

- [FlashArray Backup and Restore](../products/pure/flasharray/operations/backup-restore.md)
- [FlashArray Hardening](../products/pure/flasharray/security/hardening.md)
- [Veeam Backup and Restore](../../backup/products/veeam/operations/backup-restore/index.md)
- [Veeam and ONTAP SnapVault](veeam-ontap-snapvault-integration.md)
- [Storage Runbooks](index.md)
