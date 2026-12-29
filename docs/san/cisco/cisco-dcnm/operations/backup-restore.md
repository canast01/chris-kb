---
tags:
  - operations
  - san
description: "Back up a Cisco DCNM 11.5 appliance with appmgr, save the zoning from the switches, and restore onto a new appliance."
---
# Cisco DCNM — Backup and Restore

<div class="kb-summary">
Back up a DCNM appliance, save the zoning from the switches, and restore onto a new appliance.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Run appmgr backup"
b: "Copy it to another server"
c: "Compare the checksums"
z: "Save the zoning from the switches"
q: "Do you need to restore?" {shape: diamond}
w: "Repeat on a schedule"
n: "Install a new appliance"
r: "Choose the backup file"
v: "Check every fabric"
a -> b
b -> c
c -> z
z -> q
q -> w: "No"
q -> n: "Yes"
n -> r
r -> v
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

## Before you begin

- **Access:** root on the appliance, and a place on another server for the copy
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** read the SAN Insights note below before you make a backup. A restore needs approval and a planned time

## Back Up the Appliance

Use Cisco's `appmgr backup`, not `pg_dumpall`. For the steps, see [Disaster Recovery](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/disaster_recovery.html).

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

## Save the Zoning Too

Save the zoning from the switches too, so you don't need DCNM to recover it. On one switch in each fabric, for every VSAN:

```text
show zoneset active vsan <vsan-id>
show zoneset vsan <vsan-id>
show device-alias database
show running-config
```

Save the output on another server, and check that it's complete. `show running-config` can include sensitive information. See Cisco's [Fabric Configuration Guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x.html).

## Restore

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

## Verify

- The backup is on another server, and its checksum matches
- After a restore, every service is running and every fabric is managed
- The zoning in DCNM matches the switches

## See also

- [Cisco DCNM — Install and Upgrade](install-upgrade.md)
- [Cisco DCNM — Encryption](../security/encryption.md#encrypt-a-backup)
