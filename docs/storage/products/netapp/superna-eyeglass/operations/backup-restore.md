---
description: "Superna Eyeglass backup and restore: daily backups in /opt/superna/var/backup, Support Backup, Restore Backup and igls app restore, from Superna's 2.15.1 documentation."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Backup and Restore

<div class="kb-summary">
Backing up and restoring the Superna Eyeglass appliance: the daily automatic backup, Support Backup and Restore Backup in the web interface, and igls app restore on a new appliance.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. This protects the Eyeglass configuration, not your PowerScale data (SyncIQ and snapshots do that).

```mermaid
flowchart LR
    A["Daily backup<br/>2:00 am"] --> B["/opt/superna/var/backup<br/>(7 days)"] --> C["Copy off<br/>the appliance"]
    C --> D["Restore on a<br/>clean appliance"]
```

## Backups

- Eyeglass backs itself up daily at 2:00 am to `/opt/superna/var/backup` and keeps 7 days.
- **Support Backup** (web interface, About/Contact icon, Backup tab) makes an archive of clusters, configuration and
  logs, without SSL private keys.
- **Restore Backup** on the same tab restores one, including SSL private keys.

## Restore on a New Appliance

1. Deploy a clean appliance of the **same release** as the backup. Power off the old one.
2. Copy the backup archive to it and run:

```text
igls app restore /full_path_to_your_file.extension/
```

The command also accepts a directory. `--anyrelease` allows a limited restore across releases.

## Verify

- Clusters and policies show in the inventory, and the DR Dashboard matches what you expect

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — Health Checks](../health-checks/)
- [Superna Eyeglass — Common Issues](../../troubleshooting/common-issues/)
