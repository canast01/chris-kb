---
tags:
  - operations
  - san
---
# Brocade SANnav — Backup and Restore

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Backup and Restore](../../../../assets/san-brocade-sannav-operations-backup-restore.svg)

**Back up (SANnav 3.0.1):** go to **SANnav > Services > SANnav Backup > Backup Now**. You can also schedule daily or weekly backups. Make sure the notification says it worked, then copy the `.tar.gz` file to another server. See [Backup and Restore](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521918/v26349434.html).

- **Not included:** imported firmware files and CSI patches. Performance, event and report history is only included if you select it.
- Don't run a backup while support data is being collected. Check the free space and look for unusual file sizes.
- Keep a record of the **exact SANnav version, build and CSI patches** with each backup.

!!! danger "Before you restore"
    - A restore **stops SANnav**, and you can't interrupt it. Ask everyone to log out first.
    - Both servers need the **same version, build and CSI patches**. The license type and
      IP type (IPv4 or IPv6) must match too. A backup from a 96 GB server can't be restored
      to a 48 GB one.
    - With disaster recovery on, **you can't restore to the primary or standby server**.
    - On a different server, **the license isn't restored**.
    - After a restore or failover, unmonitor and then monitor the data-streaming switches
      again, or some performance data won't be collected.
    - **Restoring a chassis configuration is different.** SANnav 3.0.1 lists a known issue,
      "The chassis is disabled after config restore" (SANN-164122). Read the
      [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) first.

**Restore:** check that `sannavmgr` can read the file, and can read and open its folder. Then log in to the server as `sannavmgr`, run the menu below and choose the restore option. Follow [Broadcom's restore steps](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521918/v26349434/v26349490.html).

```bash
# SANnav 3.0.x: log in as sannavmgr and use the sannavcc menu
# (it can start, stop, restart, restore and show the status of SANnav)
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Sannav — Procedures](../procedures/)
- [Sannav — Health Checks](../health-checks/)
- [Sannav — Common Issues](../../troubleshooting/common-issues/)
