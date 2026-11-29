---
tags:
  - netapp
  - operations
description: "How to choose a supported SnapCenter upgrade path and prepare for the upgrade."
---
# SnapCenter — Install & Upgrade

<div class="kb-summary">
How to choose a supported SnapCenter upgrade path and prepare for the upgrade.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Install & Upgrade](../../../../../assets/storage-netapp-snapcenter-operations-install-upgrade.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Supported upgrade paths

Check your **exact version** in [NetApp's upgrade table](https://docs.netapp.com/us-en/snapcenter/release-notes/upgrade-path.html). These were the paths on 29 November 2026:

| Current version | Upgrade path |
|---|---|
| Earlier than 6.0, or 6.0 | **6.1P3**, then **6.2.3** |
| 6.0.1 | Directly to 6.1, 6.2, 6.2.1 or 6.2.2, but **not** 6.2.3. Check the table before you plan a second upgrade |
| 6.1 or 6.2 | Directly to 6.2.3 |

For the first path, NetApp says not to use 6.2.2 or any other version in between, unless
you're already using it. If you're on another version, or your table is different, ask NetApp.
**If you upgrade the server to 6.2, upgrade its plug-ins to 6.2 too.** The VMware plug-in
has its own upgrade steps.

## Before you upgrade

1. Check the release notes, and that your ONTAP, operating system, application and plug-in
   versions all work together.
2. Check that the server has the .NET and PowerShell versions NetApp requires for **each
   version** in your upgrade path.
3. Install Windows updates, restart if needed, and make sure no jobs are running.
4. [Back up the repository](../backup-restore/#protect-the-snapcenter-repository) and any
   configuration files you've changed. Check the backups, and agree on a recovery plan.
5. If you used several versions of a custom plug-in in 5.0, follow NetApp's cleanup steps
   before you upgrade to 6.0 or later. **They remove old plug-in versions**, so check each
   name and version first.
6. Follow NetApp's [upgrade workflow](https://docs.netapp.com/us-en/snapcenter/upgrade/upgrade_workflow.html) and
   [Windows server steps](https://docs.netapp.com/us-en/snapcenter/upgrade/task_upgrade_snapcenter.html). Linux servers use
   different steps, so don't use the Windows ones.

## After the upgrade

Turn the schedules back on if they were paused. If you put the server host in maintenance
mode yourself, select **Hosts > Activate Schedule**. Check the plug-in versions and scripts,
then test a backup and a safe restore for each type of application.

---

## Verify

- Every server and plug-in version is supported
- Scheduled backups have succeeded, not only ones you started by hand

---

## See also

- [Snapcenter — Procedures](../procedures/)
- [Snapcenter — Health Checks](../health-checks/)
- [Snapcenter — Deploy](../../deploy/)
