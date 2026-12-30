---
tags:
  - veeam
  - operations
description: "Upgrade Veeam Backup & Replication from 12.3 to 13.2 or install updates: order of products, checks, steps, afterwards, and the way back."
---
# Veeam — Install and Upgrade

<div class="kb-summary">
How to update Veeam 13 and how to upgrade from version 12, step by step.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Veeam ONE and\nother products"
b: "Enterprise\nManager"
c: "Backup\nserver"
d: "Proxies,\nrepositories"
e: "Jobs on"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** administrator of the backup server, and Backup Administrator
- **Changes:** the program and its database. **No backups run during this time.** The only way back is the configuration backup
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

For a new server, see [Initial Deployment](../../deploy/index.md).

## Update or Upgrade?

| You have | Way |
|---|---|
| 13.0.1 or later | [Update](#update-version-13) with the Veeam Updater |
| 12.3.1 (12.3.1.1139) or later | [Upgrade](#upgrade-from-version-12) with the ISO |
| Older | Ask Veeam support |

## Update Version 13

1. If you use Enterprise Manager, update that **first**
2. Stop all restores. Stop and disable the jobs. Close all consoles
3. Make a configuration backup
4. Open the **Veeam Updater**, choose the updates, and click **Install Updates Now**
5. Open the console. The first start may need **Run as administrator**
6. Let the wizard update the proxies and repositories. Turn the jobs on again

## Upgrade from Version 12

### Check First

- [ ] The support contract is valid on the day when the new build was made
- [ ] vCenter and ESXi are **7.0 or later**
- [ ] The operating system of the server is supported by version 13
- [ ] Ports **443** and **6162** are free on the backup server. Without 443, the upgrade stops
- [ ] Free disk space: at least three times the ISO file, and 5 GB on the system disk
- [ ] No *old backup copy jobs* and no *per-machine backups with one metadata file*. Convert or detach them first
- [ ] No repository inside the folder of another repository
- [ ] Extents with immutability all have the same lock time
- [ ] Remote PostgreSQL: `max_connections = 3000` and `max_wal_senders = 0`
- [ ] Your own changes in `AntivirusInfos.xml` are saved. The upgrade replaces that file
- [ ] Scripts run with **PowerShell 7** (`pwsh.exe`). The old `powershell.exe` doesn't work any more

The full list: [13.2 release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html).

### Order of the Products

1. **Veeam ONE**, Recovery Orchestrator, Service Provider Console, Veeam Backup for Microsoft 365 on the same server
2. **Enterprise Manager**
3. **Backup server.** If Enterprise Manager is on the same machine, upgrade both directly after each other, **without a restart between them**
4. Proxies, repositories and consoles
5. Agents and plug-ins

### Steps

1. Wait until all jobs and restores are finished. Disable the jobs
2. Make an **encrypted** configuration backup, and copy it to another computer
3. If the server is a VM, turn it off and make a snapshot. **Delete the snapshot after a few days**
4. Close all consoles. Mount the ISO, and start `Setup.exe`
5. Choose **Upgrade**. Read what the configuration check reports, and repair it
6. Install the newest update for 13.2
7. Open the console. The wizard updates the other servers. **Jobs fail on servers with old components**
8. Open each virtual lab, and click through its wizard once
9. Turn the jobs on again. Start one job for each type, and restore one file

### What's Different Afterwards

- The server can be slow for up to an hour, because it cleans its database
- Jobs with *active full* backups: the next copy job, tape job and offload can once be as big as a full backup
- **The first offload to object storage takes long.** Plan for it
- Proxmox VE and Nutanix AHV: the first backup reads everything
- New jobs count days, not restore points. Old jobs stay as they are
- NTLM will go away. Veeam wants Kerberos

## Move from Windows to the Appliance

New in 13.2. Both servers need **exactly the same version**.

1. Install the appliance, and load the license
2. On the Windows server: stop restores, and turn off MFA for the account that runs the tool
3. Remove what the tool doesn't accept, for example some storage systems. See [the list](https://helpcenter.veeam.com/docs/vbr/userguide/vbr_config_win_to_lin_migrate_byb.html)
4. Start the **Migration Tool**. It disables the jobs, copies the settings, and turns the old backup services off
5. Afterwards: the old server is still there as a **managed server**, with its repositories. Its proxies are disabled
6. Set these again by hand: registry values, `appsettings.json`, and four-eyes authorization

## If It Goes Wrong

1. Don't start jobs with a half-finished upgrade
2. Save the logs from `%ProgramData%\Veeam\Setup\Temp`, and [open a case](../../troubleshooting/escalation/index.md)
3. To go back: use the snapshot, **or** install the old version on an empty server and restore the configuration backup from before
4. **Backups that the new version has already written may not be readable for the old one.** So decide before you turn the jobs on

## Finished When

- [ ] **Help > About** shows the new build
- [ ] No server says **Out of date** under **Backup Infrastructure**
- [ ] All jobs are on again, and ran once
- [ ] One file was restored

## See also

- [Release Notes](../../release-notes.md)
- [Initial Deployment](../../deploy/index.md)
