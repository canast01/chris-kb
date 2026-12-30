---
tags:
  - san
  - operations
description: "Back up Nexus Dashboard 4.3.1, keep the encryption key safe, and restore to the same version. A restore cannot be undone."
---
# Cisco Nexus Dashboard — Backup and Restore

<div class="kb-summary">
How to make a backup that works, and how to use it.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
q1: "Is the backup from\nthe same version?" {shape: diamond}
q2: "Do you have the key?" {shape: diamond}
q3: "Is the cluster new\nand empty?" {shape: diamond}
no: "You can't restore it"
full: "Full or Config-only"
conf: "Config-only"
q1 -> no: "No"
q1 -> q2: "Yes"
q2 -> no: "No"
q2 -> q3: "Yes"
q3 -> full: "Yes"
q3 -> conf: "No"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** a backup is safe. **A restore replaces settings and can't be undone**
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## What to Back Up

| Type | What's in it |
|---|---|
| **Config-only** | Settings, templates, rules and schedules |
| **Full** | The same, and statistics and counters. Much larger |

!!! danger "Full backups don't encrypt everything"
    Telemetry operational data in a full backup **isn't encrypted**. Encrypt the storage where you keep it.

This backs up **Nexus Dashboard**. Back up the configuration of your **switches** as well. See [Cisco MDS](../../mds/operations/index.md).

## Make a Backup

First, set up a place on another system, with SFTP or SCP: **Admin > System Settings > General**, remote storage.

1. **Admin > Backup and Restore**
2. Create a backup. Choose the type and the remote storage
3. Enter an encryption key

!!! danger "Lose the key, and the backup is useless"
    Cisco can't recover it. Put the key in your password vault **before** you start the backup, and not on the cluster.

4. Wait until it's finished, and check that the file is on the other system

## Set a Schedule

1. **Admin > Backup and Restore > Backup Schedules > Create backup schedule**
2. Enter a name, type, remote storage and key
3. Choose the start, and every 24 hours, 7 days or 30 days
4. **Create**

Telemetry data can only be saved every 7 days. We suggest a config-only backup each day, **and one before each change**.

## Restore

!!! danger "Before you restore"
    - **You can't undo it.** Make a new backup of the current system first
    - The version must be **exactly the same**. A backup from 3.2.2m can't be restored to 4.3.1
    - You normally need the same number of nodes, or more
    - **The cluster takes the name from the backup** in 4.3.1. Check what uses the current name
    - A **Full** restore needs a new, empty cluster

1. **Admin > Backup and Restore**, then choose to restore
2. Choose the file, and enter its key
3. Choose **Config-only** or **Full**
4. Read the summary, and confirm
5. Wait. Don't restart nodes

!!! warning "The switches keep their own settings"
    A restore changes what Nexus Dashboard knows. The switches can be different. For example, a switch policy that you added after the backup disappears from Nexus Dashboard, but its settings **stay on the switch**. Compare them before you change anything.

All the rules: [Backing up and restoring](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/backing-up-and-restoring-your-nd.html).

## Test It Twice a Year

Restore a backup to a test cluster of the same version. **Keep that cluster away from your real switches**, so that two systems don't manage them at once.

## Verify

- The newest backup is less than 24 hours old, and on another system
- Someone else on your team can find the key
- After a restore: `acs health` is clean, the fabrics are there, and people can sign in

## See also

- [Install and Upgrade](install-upgrade.md)
- [Common Issues](../troubleshooting/common-issues.md)
