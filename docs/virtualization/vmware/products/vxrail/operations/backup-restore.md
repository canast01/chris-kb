---
description: "VxRail 8.0.x backup and restore: recovery bundle, vxm_backup_restore.py, backup policy options and vCenter file-based restore, from Dell's documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — Backup and Restore

<div class="kb-summary">
Backing up VxRail 8.0.x following Dell's guide: back up the recovery bundle to the primary datastore, then back up VxRail Manager with vxm_backup_restore.py manually or on a schedule (optionally to SFTP); back up vCenter with its own file-based backup, and restore it following Dell's procedure.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

- Before the first backup (and after each upgrade), copy `recoveryBundle.zip` to the primary datastore.
- The backup script restarts services when it finishes, and some features may be unavailable while it runs.

```mermaid
flowchart LR
    A["Recovery bundle<br/>to datastore"] --> B["vxm_backup_restore.py -b"] --> C["Schedule policy<br/>(SFTP optional)"]
```

## Manual Backup

Open the VxRail Manager console, log in as `mystic` and `su` to root (or as root), then:

```bash
cd /mystic/vxm_backup_restore/
mcp_python vxm_backup_restore.py -b
```

```text title="Notes"
Use "python vxm_backup_restore.py -b" on 8.0.240 and earlier. On 8.0.370 and later, vxm_backup_restore_limited_bandwidth.py
is available for limited-bandwidth sites.
```

## Backup Policy

Options include `--period` (manual, daily, weekly, monthly), `--hour`, `--minute`, `--rotation`, `--keeplog` and
`--location` (SFTP only). The script also has password options for the SFTP server and backup encryption; use the wizard
so passwords aren't typed on the command line. The schedule uses VxRail Manager's time zone (check with `date`).

## vCenter

Back up vCenter with its file-based backup. Dell's guide has a chapter on restoring vCenter from it.

## Verify

- A recent backup exists and the recovery bundle on the datastore matches the current version

---

## See also

- [VxRail — Procedures](../procedures/)
- [VxRail — Common Issues](../../troubleshooting/common-issues/)
- [VxRail — Health Checks](../health-checks/)
