---
tags:
  - operations
  - san
description: "FabricOS backup and restore: configupload to FTP/SCP, firmwaredownload staging, disaster recovery from a saved config, and switch replacement procedure."
---
# FabricOS — Backup & Restore

<div class="kb-summary">
FabricOS backup and restore: `configupload` to FTP/SCP, `firmwaredownload` staging, disaster recovery from a saved config, and switch replacement procedure.

*Applies to: Brocade FOS 9.x*
</div>
![FabricOS — Backup & Restore](../../../../assets/san-brocade-fabric-os-operations-backup-restore.svg)

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup and Restore Flow

```d2
direction: right

change: "Pre-Change / Scheduled" {shape: rectangle}
cfgsave: "cfgsave\n(flush zone DB to flash" {shape: rectangle}
upload: "configupload -all -scp\n(full switch config to backup server" {shape: rectangle}
record: "Record filename + timestamp\nin change ticket" {shape: rectangle}
failure: "Switch Failure / Rollback" {shape: rectangle}
newSwitch: "Boot replacement switch\nin isolation" {shape: rectangle}
domainId: "Set static domain ID\n(match original" {shape: rectangle}
download: "configdownload -all -scp\n(restore from backup" {shape: rectangle}
reboot: "Reboot\n(always)" {shape: rectangle}
connectISL: "Connect ISL cables\nto core switch" {shape: rectangle}
verify: "Verify: fabricshow\nnsshow · cfgshow" {shape: rectangle}
activate: "cfgenable zoneset-name\ncfgsave" {shape: rectangle}
done: "Restore Complete" {shape: rectangle}

change -> cfgsave
cfgsave -> upload
upload -> record
failure -> newSwitch
newSwitch -> domainId
domainId -> download
download -> reboot
reboot -> connectISL
connectISL -> verify
verify -> activate
activate -> done
```

### Restore Notes

- **Disable the switch first.** This is needed for everything except SNMP and MAPS settings, and it stops traffic. See [configDownload](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configDownload_922.html).
- **Always reboot afterwards.** Broadcom strongly recommends it, even if you aren't asked to.
- **Existing zoning may remain.** It's only replaced if the file has `clear:` just before its zoning lines. Restore to an isolated replacement switch with no old zoning. Don't edit the file by hand.
- **With Virtual Fabrics, you need two files:** the Virtual Fabric file (`-vf`) and the system file (`-all`). Restore the `-vf` file first.
- **Some settings need separate steps.** F_Port trunking isn't saved, and the switch name, IP address and security settings aren't restored. Check the list on Broadcom's page.
- Check which Fabric OS versions the backup can be restored to.
- Set the right domain ID before connecting a replacement switch to the fabric.

---

## Zone Database Backup (cfgsave)

`cfgsave` writes the current in-memory zone configuration (including any unsaved changes) to the switch's persistent flash storage. It commits the open transaction without enabling a different configuration. `cfgenable` also commits it and updates flash. Uncommitted changes can be lost.

```bash
# Save zone database to flash
cfgsave

# Confirm the active zone set
cfgshow | head -20
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Configuration save failed: Flash memory full` | Run `cfgsize` to check the zoning database size. Don't use `cfgdelete` to free up space: it deletes zoning configurations, not backups. |

The zone database is included in the `configupload` archive. However, always run `cfgsave` immediately after any zoning change — before running `configupload` — so that the backup captures the latest zone state.

---

## Backup Schedule and Retention

| Trigger | Action |
|---|---|
| Pre-change (any maintenance window) | Manual `configupload` snapshot to dedicated pre-change directory |
| Weekly scheduled | Automated `configupload` via Ansible playbook or cron |
| Pre-firmware upgrade | Manual snapshot before and after upgrade |
| Post-zone change | Manual snapshot after confirming changes are correct |

Retention:
- Daily backups: 30 days
- Weekly backups: 6 months
- Pre-change snapshots: retained until the change is closed and validated

Store backups on a server outside the SAN fabric (not relying on FC connectivity) — typically the OOB management or backup network.

---

## Automated Backup with Ansible

The Ansible playbook in the [Scripts](scripts.md) page automates nightly `configupload` across all switches. Key steps:

1. Ensure SSH key-based authentication is configured from the Ansible control node to each switch.
2. Set the `backup_server` variable to the SCP server IP and `backup_path` to the destination directory.
3. Run the playbook nightly via cron or a scheduling tool:

```bash
ansible-playbook -i inventory brocade_backup.yml
```

Each switch backup is archived with a datestamp in the filename: `<switchname>_config_20250507.cfg`.

---

## Manual Backup Procedure

Use this procedure before any change that touches the zone database, port configuration, or switch settings.

```bash
# Step 1 — Confirm switch is healthy
mapsdb --show
fabricshow

# Step 2 — Save zone database to flash
cfgsave

# Step 3 — Upload configuration to backup server
configupload -all -scp "10.0.0.5,svcbackup,/backups/brocade/dc1-san-sw01_pre-change_20250507.cfg"
# Success shows "configUpload complete". With Virtual Fabrics, also run configupload -vf
# and save it to a separate file (vf-conf_xx.txt, where xx is the platform ID).

# Step 4 — Note the filename and timestamp in the change record
# Step 5 — Confirm the file exists on the backup server before proceeding
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `cfgsave: Configuration save failed - insufficient flash space` | Run `cfgsize` to check the zoning database size. Don't use `cfgdelete` to free up space: it deletes zoning configurations, not backups. |

---

## Restore Validation

After restoring a configuration (for example, after a switch replacement), run these checks to confirm the restore was successful.

```bash
# 1. Confirm zone database is correct
cfgshow                # Zone sets, zones, and aliases should match pre-failure state
alishow                # All expected aliases present

# 2. Activate the zone set if not automatically restored
cfgenable <zoneset-name>
cfgsave

# 3. Confirm all devices log back in
nsshow                 # All expected hosts and storage targets logged in
nsallshow              # Check across all domains

# 4. Confirm fabric is healthy
fabricshow             # All switches present, correct principal switch
islshow                # All ISLs up and at correct speed
switchshow             # All ports in expected state

# 5. Check host multipath from the host side
# VMware: esxcli storage nmp device list
# Linux:  multipath -ll
```

---

## Switch Replacement — Config Restore

When replacing a failed switch with the same model:

1. Boot the replacement switch in isolation (not connected to the fabric).
2. Assign the static domain ID to match the original switch:
   ```bash
   configure
   # At the Fabric Parameters prompt, answer yes to "Insistent Domain ID Mode"
   # Set the Domain ID to the value from the SAN design register
   ```
3. Restore the configuration from the most recent backup:
   ```bash
   # Only on the isolated replacement switch. With Virtual Fabrics, restore the -vf file first.
   switchdisable
   configdownload -all -scp "10.0.0.5,svcbackup,/backups/brocade/dc1-san-sw01_config_20250507.cfg"
   ```
4. Check for `configDownload complete`, then **always reboot**. Before you connect any ISLs, check the domain ID, zoning (`cfgshow`) and that the switch is enabled.
5. Connect ISL cables to the core switch.
6. Verify the switch joins the fabric:
   ```bash
   fabricshow        # Replacement switch appears with the correct domain ID
   topologyshow      # ISL path visible
   nsshow            # Devices log back in through the replacement switch
   ```
7. Activate the zone set if needed:
   ```bash
   cfgenable <zoneset-name>
   cfgsave
   ```
8. Update the CMDB with the new serial number and verify the support contract is transferred.

---

## Backup Integrity Check

Periodically verify that backup files are intact and restorable. For SCP-based backups, check that the file size is non-zero and the datestamp is current.

```bash
# On the backup server — list recent backups for a switch
ls -lh /backups/brocade/ | grep dc1-san-sw01

# Spot-check a backup file
head -20 /backups/brocade/dc1-san-sw01_config_20250507.cfg
# Expected: should begin with switch identity and FOS version comments
```

A valid config backup file begins with a comment block identifying the switch hostname, serial number, FOS version, and backup timestamp. If the file is empty or contains only error messages, the backup failed and must be re-run.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Fabric Os — Procedures](procedures.md)
- [Fabric Os — Health Checks](health-checks.md)
- [Fabric Os — Common Issues](../troubleshooting/common-issues.md)
