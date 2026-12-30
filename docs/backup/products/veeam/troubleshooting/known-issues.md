---
tags:
  - veeam
  - troubleshooting
description: "Known problems in Veeam 13.2 from the release notes: upgrade, proxies, HotAdd, scale-out repository, high availability and tape, with workarounds."
---
# Veeam — Known Issues

<div class="kb-summary">
Known problems in version 13.2, and what to do about them.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Your platform\nand version"
b: "Known problem\nin this list?"
c: "Use the\nworkaround"
d: "Common Issues,\nthen support"
a -> b
b -> c: "yes"
b -> d: "no"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Viewer to compare
- **Changes:** nothing on this page by itself
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

These come from [Veeam's 13.2 release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html). The full list there is much longer. **Read the part for your platform before an upgrade.**

For error messages in daily work, see [Common Issues](common-issues/index.md).

## Upgrade

| Problem | When | What to do |
|---|---|---|
| Backup of Linux machines fails | From 12 to 13, if a mount point in `/etc/fstab` has a coded space | Rename the mount point, or ask support |
| Upgrade fails with a remote PostgreSQL | The settings aren't the recommended ones | Set `max_connections = 3000` and `max_wal_senders = 0` before |
| `An unexpected error occurred` in the web UI | The page was open during the upgrade | Reload the page |
| `Failed to fetch` in the Veeam Updater | The updater updates itself | Wait, and reload |
| Azure restore proxy: `Failed to start Azure proxy VM` | From 12.3.2 | Remove the old proxy, and make a new one |
| IBM FlashSystem: `CMMVC6035E` | Old plug-in | Update the plug-in |
| Nodes **Backups > Disk** and **Tape** open very slowly | After 13.1, with very many tape records | Fixed in 13.1.2 |
| Copy job or tape job is suddenly as big as a full backup | First run after an *active full* | Normal, once |

## VMware

| Problem | When | What to do |
|---|---|---|
| RHEL 10 doesn't work as a proxy | `libcrypt.so.1` is missing | Install the library, or use another Linux |
| `NFC storage connection is unavailable` | Proxy on Debian or Ubuntu can't resolve the names of vCenter and ESXi | Repair DNS |
| Job uses network mode for the proxy itself | A proxy can't back up itself with HotAdd | Normal. Better: don't back up proxies |
| HotAdd doesn't work | VM has IDE disks | Use network mode, or change the disk to SCSI |
| Windows proxy is never used | VMware Tools are missing on it | Install them |
| Restore of a disk fails with `unitNumber` | SCSI slot above 15 | Add a paravirtual SCSI controller to the VM |

## Appliance and High Availability

| Problem | When | What to do |
|---|---|---|
| Jobs with HotAdd fail | You add a storage device to the appliance while they run | Wait until no job runs |
| `Upgrading the backup server database` fails on a cluster node | Upgrade | Restart the node |
| Maintenance job of the cluster fails | The two nodes have different log folders | Set the same folder on both, and restart both |

## Hardened Repository

| Problem | When | What to do |
|---|---|---|
| The health check finds damage, but doesn't repair it | Always on immutable repositories | Start an **Active Full** |
| Old backups aren't deleted any more, with a warning | The clock jumped by more than 24 hours | Repair the time source. Then ask support |

## Check for News

- Fixes in each update: [KB4738](https://www.veeam.com/kb4738) for version 13, [KB4696](https://www.veeam.com/kb4696) for version 12
- [Release Notes](../release-notes.md) on this site
