---
tags:
  - operations
  - san
---
# Cisco DCNM — Backup and Restore

*Applies to: Cisco MDS / NX-OS*
![Cisco DCNM — Backup and Restore](../../../../assets/san-cisco-cisco-dcnm-operations-backup-restore.svg)

!!! danger "DCNM is no longer supported"
    Cisco support ended on **April 30, 2026** for DCNM [11.5(1)-11.5(4)](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html), and on
    **October 31, 2025** for [11.0-11.4](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html). Cisco names Nexus Dashboard Fabric
    Controller (NDFC) as the replacement. Plan your move, and use these pages only to run
    DCNM until then.

**Back up (DCNM 11.x appliance):** use Cisco's `appmgr backup`, not `pg_dumpall`. For the steps, see [Disaster Recovery](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/disaster_recovery.html).

```bash
# Run on the appliance. In a cluster, run it on every node (active, standby and compute).
appmgr backup

# Or schedule it, and send each backup to another server (11.4(1) and later)
appmgr backup schedule <hh>:<mm> destination <user>@<host>:<dir>
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/disaster_recovery.html
```

- Copy each backup to another server, and check that the copy has the same checksum.
- Keep a record of the DCNM version, the deployment type and each node's name.
- **SAN Insights:** Cisco's upgrade steps say not to run `appmgr backup` if you use it. Read [Upgrading DCNM](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/upgrading_cisco_dcnm.html) first.
- **Windows and RHEL installs** are different. Follow Cisco's guide for your install type.

```bash
# Key configuration directories
tar -czf /var/backup/dcnm/dcnm-config-$(date +%Y%m%d).tar.gz \
  /usr/local/cisco/dcm/dcnm/conf/ \
  /etc/ssl/dcnm/ \
  /var/dcnm/

scp /var/backup/dcnm/dcnm-config-$(date +%Y%m%d).tar.gz \
    bkp@backup-server.corp.example.com:/backups/dcnm/config/
```

```text title="Expected output"
tar: removing leading `/' from member names
/usr/local/cisco/dcm/dcnm/conf/
/etc/ssl/dcnm/
/var/dcnm/
dcnm-config-20240115.tar.gz

bkp@backup-server.corp.example.com's password: 
dcnm-config-20240115.tar.gz                    100%  245MB   18.2MB/s   00:13
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `tar: /usr/local/cisco/dcm/dcnm/conf/: Cannot open: No such file or directory` | Verify the DCNM installation path matches your environment with `ls -d /usr/local/cisco/dcm/dcnm/conf/` before running the backup. |
    | `scp: /backups/dcnm/config/: No such file or directory` | Create the destination directory on the backup server with `ssh bkp@backup-server.corp.example.com mkdir -p /backups/dcnm/config/` first. |
    | `Permission denied (publickey,password).` | Ensure SSH key-based authentication is configured for the `bkp` user or provide the correct password when prompted. |
**Zoning:** save this from the switches too, so you don't need DCNM to recover it. On one switch in each fabric, for every VSAN:

```text
show zoneset active vsan <vsan-id>
show zoneset vsan <vsan-id>
show device-alias database
show running-config
```

Save the output on another server, and check that it's complete. `show running-config` can include sensitive information. See Cisco's [Fabric Configuration Guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x.html).

!!! danger "Don't delete the DCNM databases to restore them"
    Our old steps ran `DROP DATABASE` before checking the backup. If the backup was bad,
    the data was lost. Use Cisco's steps, and keep the old system until you've checked
    the new one. Never run both with the same IP address.

**One server:** install a **new** appliance, and choose the backup file in the web installer. Then check the services:

```bash
appmgr status all
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/disaster_recovery.html
```

**Clusters:** install new nodes with the **same hostnames**, then restore each one from **its own backup** in Cisco's order: active, standby, then compute. Follow all of Cisco's [cluster steps](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/disaster_recovery.html). They use a special restore setting, and telemetry must be stopped first. Check each file name, because Cisco's example for the third compute node uses the standby node's backup. DCNM isn't supported any more, so **practice the restore first**.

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

- [Cisco Dcnm — Procedures](../procedures/)
- [Cisco Dcnm — Health Checks](../health-checks/)
- [Cisco Dcnm — Common Issues](../../troubleshooting/common-issues/)
