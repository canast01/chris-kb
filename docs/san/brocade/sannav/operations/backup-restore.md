---
tags:
  - operations
  - san
description: "Schedule Brocade SANnav 3.0.x backups, keep copies on another server, and restore to a server with the same version and build."
---
# Brocade SANnav — Backup and Restore

<div class="kb-summary">
Schedule SANnav backups, keep copies somewhere else, and restore them safely.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
b: "Weekly full backup"
c: "Copy it to another server"
q: "Same version, build and patches?" {shape: diamond}
r: "Restore from the menu"
no: "Install the matching version"
v: "Check the switches and license"
b -> c
c -> q
q -> r: "Yes"
q -> no: "No"
no -> r
r -> v
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** **Server Backup** rights in SANnav to make a backup, and the `sannavmgr` account to restore one
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** a restore stops SANnav, so agree on a time first

!!! warning "Don't use VM snapshots as your backup"
    Broadcom doesn't support VMware snapshots for backing up or restoring the SANnav VM. Use SANnav's own backup.

## Choose Where Backups Go

1. Create a folder **outside** the SANnav installation folder. It can be on another server that's mounted on this one
2. Give `sannavmgr` permission to read and write there
3. Go to **SANnav > Services > SANnav Backup**, and enter the full path in **Backup Location**
4. Choose **Validate All Locations**, then **Save**

You can add a second location. A backup that's only on the SANnav server is lost with it, so **keep a copy somewhere else**.

## Schedule the Backups

You can have two schedules: one daily and one weekly, or two weekly. They must start **more than three hours apart**.

1. On the same page, choose **New Backup** and give it a name
2. Pick the location, then **Daily** or **Weekly**, and the time
3. For the weekly one, select the optional data: performance, events and reports
4. Turn on **Backup Schedule**. Without it, nothing runs
5. Turn on **Purge Schedule** if you want old scheduled backups deleted, and choose the number of days
6. Choose **Save**

Broadcom recommends a **full backup every week**. A full one every day can slow the server.

## Back Up Now

Do this before every upgrade or big change:

1. Go to **SANnav > Services > SANnav Backup > Backup Now**
2. Pick the location, and select the optional data if you need the history
3. Wait for the message that says it worked
4. Copy the `.tar.gz` file to another server
5. Write down the **exact SANnav version, build and CSI patches** (special fixes from support)

- **Don't start a backup while support files are being collected**
- Backups that you start yourself are never deleted automatically
- Imported firmware files and CSI patches **aren't in the backup**
- The switches' own settings are separate. See [Fabric OS backups](../../fabric-os/operations/backup-restore.md)

## Restore

!!! danger "Before you restore"
    - A restore **stops SANnav**, and you can't interrupt it. Ask everyone to log out first.
    - Both servers need the **same version, build and CSI patches**. The license type and IP type (IPv4 or IPv6) must match too.
    - A backup from a 96 GB server can't be restored to a 48 GB one.
    - With disaster recovery on, **you can't restore to the primary or standby server**.
    - On a different server, **the license isn't restored**.

1. Check that `sannavmgr` can read the file, and can open its folder
2. Log in to the server as `sannavmgr` and open the menu:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

3. Choose **6) Manage SANnav System Configurations**
4. Choose **8) Restore SANnav Data**
5. Enter the full path to the backup file, and wait for it to finish

See [Broadcom's restore steps](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521918/v26349434/v26349490.html).

## After a Restore

- Import the firmware files again
- If you use SAML, add SANnav's details to the login provider again
- **Unmonitor and then monitor** the switches that send performance data. Otherwise, some of it won't be collected
- **Restoring a chassis configuration is different.** SANnav 3.0.1 has a known issue, "The chassis is disabled after config restore" (SANN-164122). Read the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) first

## Verify

- **Outputs** shows the new backup, and its size looks normal
- A copy is on another server
- After a restore, every service is running and every switch is reachable

## See also

- [Brocade SANnav — Install and Upgrade](install-upgrade.md)
- [Brocade SANnav — Health Checks](health-checks.md)
