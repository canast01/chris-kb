---
tags:
  - dell
  - operations
description: "PowerMax snapshots with SnapVX: what they protect, how many you can have, snapshot policies, looking inside one, and what a restore does."
---
# PowerMax — Backup & Restore

<div class="kb-summary">
PowerMax snapshots with SnapVX: what they protect, how many you can have, how to look inside one, and what a restore does.

*Applies to: PowerMax 2500 / 8500*
</div>

**A snapshot isn't a backup.** It's on the same array. If the array is lost, so are its snapshots. Keep a tested backup on another system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Production volumes"
s: "Snapshot"
l: "Other volumes,\nfor a test server"
o: "Backup on\nanother system"
p -> s: "policy"
s -> l: "link: safe to look"
s -> p: "restore: overwrites"
l -> o
```

## Before you begin

- **Access:** the *Monitor* role is enough to look. Changes need *Storage Admin*
- **Read first:** [Before any PowerMax change](procedures.md#before-any-powermax-change). With replication, also the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change)
- **Names:** check the array ID, the storage group and the snapshot **twice**

The facts come from Dell's guides, as quoted in web search. Check the guide for your version.

## How Many Snapshots

| Limit | Number |
|---|---|
| Snapshots per volume, **all together** | 1,024 |
| Made by a **snapshot policy** | up to 1,024 |
| Made by hand, in Unisphere or with SYMCLI | 256 |
| Linked target volumes per source volume | 1,024 |

Older versions of this page said 256 for everything, and 8 linked targets. That was wrong.

Source: [Snapshot policies](https://www.dell.com/en-us/infohub/articles/dell-emc-powermax-and-vmax-all-flash-snapshot-policies-2), [Oracle on PowerMax](https://www.dell.com/en-us/infohub/articles/dell-powermax-2500-and-8500-best-practices-for-mission-critical-oracle-databases).

## Make Snapshots on a Schedule

Use a **snapshot policy** in Unisphere. It makes the snapshots, deletes old ones, and warns you if some are missing.

1. Choose how often. The shortest time is 10 minutes.
2. Choose how many to keep, or how long.
3. Add the storage groups.
4. Turn on the **compliance alert**.

**Snapshots made by hand stay forever** unless you set a *time to live*. Always set one.

A policy makes snapshots that look like after a power failure (*crash-consistent*). Most databases can start from that. For more, let the backup software prepare the app first.

### Secure Snapshots

Nobody can delete a *secure* snapshot before its time is over. That helps against attackers. But:

- **You can't delete it either**, only with Dell Support. You can make the time longer, never shorter
- **When the array is full, it stays**, and writes of your hosts can fail instead

So start with a **short time**, and watch the space.

Source: [PowerMax cybersecurity](https://www.dell.com/en-us/infohub/articles/dell-powermax-cybersecurity-4), [Secure snaps rules](https://www.dell.com/support/manuals/en-us/solutions-enabler/esd_p_se_tf_cli_user_guide_snapvx_10/secure-snaps?guid=guid-b7ce3f16-4a99-4258-bb5d-0cc81ad2f0f9).

## Look at Snapshots

These only read:

```text
symsnapvx -sid <SymmID> list
symsnapvx -sid <SymmID> -sg <storage_group> list -detail
symcfg -sid <SymmID> list -srp -detail
```

*Generation* 0 is the **newest** one with that name. When a new one is made, all numbers move up by one. So look again right before you use a number. In scripts, use the **snapshot ID**: it never changes.

## Get Back Some Files

This is the safe way. Production doesn't change.

1. Have a storage group with **empty** volumes of the same size, for a **test server**. What's on them is lost.
2. **Link** the snapshot to these volumes, in Unisphere.
3. Mount them on the test server. **Never on the original server**: the disks look the same there, and it can mix them up.
4. Copy what you need.
5. Unmount, then unlink.

A snapshot with a link can't be deleted. If its time is over, it waits until the last link is gone.

Source: [Link a snapshot](https://www.dell.com/support/manuals/en-us/solutions-enabler/esd_p_se_tf_cli_user_guide_snapvx_10/link-a-snapvx-snapshot?guid=guid-1ab40282-b742-4033-947d-b3ee6bfe9000).

## Restore Whole Volumes

!!! danger "This overwrites production"
    Everything written **since the snapshot** is lost. Look inside the snapshot first, with a link. Get the approval of the owner in writing.

What happens, so that you can plan it. Use Dell's steps for your version, and a second person:

1. Stop the app, and **unmount the volumes on all hosts**.
2. **Make a new snapshot of how it is now.** Then you can still come back.
3. With SRDF: **stop, and plan it with Dell Support.** The old data can also go to the other site.
4. Restore the storage group from the chosen snapshot. Check name, generation **and time**.
5. The volumes can be used when the command is finished. The rest is copied in the background.
6. Mount, and let the owner check the data. Then start the app.
7. Later, **end the restore session**. Only then can the snapshot be deleted. This is a different action than deleting the snapshot. **Mix them up, and your snapshot is gone.**

Source: [Restore production volumes](https://www.dell.com/support/manuals/en-us/solutions-enabler/esd_p_se_tf_cli_user_guide_snapvx_10/create-targetless-snapvx-snapshots-and-restore-production-volumes?guid=guid-1b60d6d1-24e4-4848-bbd9-d31e541976d6).

## Backup Software

| Software | Good to know |
|---|---|
| **Veeam** | Needs the *Dell PowerMax Plug-In*. FC or iSCSI only, **not NVMe-oF**. It skips RDM disks **without an error**, and doesn't do vVols. Each proxy needs exactly one storage group whose name starts with `VEEAM_` |
| **Commvault** | *IntelliSnap* supports PowerMax over FC, and iSCSI with SnapVX |
| **Others** | Follow the guide of the vendor for your versions |

Each tool deletes its own snapshots. **Don't delete them by hand** while a job is running. Check now and then that none are left behind.

Sources: [Veeam KB 4200](https://www.veeam.com/kb4200), [Dell's guide to the plug-in](https://www.delltechnologies.com/assetlink/doc/en-us/h18694-powermax-veeam-plug-in-en-dl1lkrv-original.pdf), [Commvault](https://documentation.commvault.com/saas/dell_emc_powermax_vmax3_vmax_symmetrix_for_snapshot_storage.html).

## Watch the Space

Snapshots only keep what changed. But a busy database changes a lot, and **many old snapshots fill the array**. Then normal snapshots fail first.

- Set an alert on the storage pool (SRP) well before it's full
- Look for snapshots without a time to live
- **Don't delete snapshots just to get space back.** Ask who needs them. It may be the last good copy

## Verify

- [ ] Each important storage group has a policy, and it's *compliant*
- [ ] No snapshot is older than it should be
- [ ] The backup on the other system is good, too
- [ ] Someone linked a snapshot this quarter, and checked the data
- [ ] After a restore: the owner has checked the data, the restore session is ended, and new snapshots are made

Nothing here was run on a real array.

## See also

- [PowerMax — Procedures](procedures.md)
- [PowerMax — Health Checks](health-checks.md)
- [PowerMax — Common Issues](../troubleshooting/common-issues.md)
