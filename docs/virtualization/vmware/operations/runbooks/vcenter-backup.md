---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "How to back up vCenter from its management page, set a schedule, check the backup and restore it."
---
# vCenter File-Based Backup Runbook

<div class="kb-summary">
Back up vCenter before every change, and on a schedule. vCenter keeps running during the backup.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

v: "vCenter"
p: "Management page\nport 5480"
s: "Backup server\nSFTP, NFS, SMB..."
i: "vCenter installer\nof the same version"
n: "New vCenter"

p -> v: "starts the backup"
v -> s: "sends the files"
s -> i: "restore reads them"
i -> n: "deploys, then copies\nthe data"
```

## Before you begin

- **Access:** the vCenter `root` password
- **Backup server:** the folder must exist, and the account must be able to read and write. The server must allow at least 10 connections at the same time for each vCenter
- **Protocol:** SFTP, FTPS, HTTPS, NFS, SMB, FTP or HTTP. **FTP and HTTP aren't secure**
- **User name and password:** plain ASCII characters only
- **Encryption password:** store it in your password vault. **Without it, you can't restore an encrypted backup**

## Back up now

1. Open `https://<vcenter-fqdn>:5480` and log in as `root`.
2. Select **Backup → Backup Now**.
3. Enter the location, for example `sftp://<server>/<folder>`, and the account.
4. Enter an encryption password.
5. Choose whether to include **Stats, Events, and Tasks**. This makes the backup larger.
6. Start it, and wait until **Activity** shows that it's complete.

For automation, use [the API example](../../products/vcenter/operations/procedures.md#back-up-vcenter).

## Set a schedule

1. Select **Backup → Configure**.
2. Enter the same details, and choose daily, weekly or custom.
3. Choose how many backups to keep. This number also applies to backups that you start by hand.

There can be only one schedule.

## Check the backup

- [ ] **Activity** shows the newest backup as complete
- [ ] The files are on the backup server, with today's date
- [ ] The encryption password is in the vault
- [ ] The vCenter installer ISO of **the same version and build** is saved
- [ ] The distributed switch settings are exported separately
- [ ] You've tested a restore, in a separate network

## Restore

!!! danger "A restore replaces vCenter"
    Changes made after the backup are lost. Try to repair vCenter first, and open a support case. **Power off the old vCenter before you start.** If you use vCenter HA, power off all three nodes.

You need: the ISO of the same version, the backup location, the encryption password, and working forward and reverse DNS. The target host can't be in lockdown mode, in maintenance mode or in a cluster with fully automated DRS.

1. Mount the ISO, and start the installer in the `vcsa-ui-installer` folder.
2. Select **Restore**, and enter the backup location and password.
3. **Stage 1** deploys a new vCenter. Choose a storage size that is large enough for the old data.
4. **Stage 2** copies the data from the backup.

**After the restore, check these.** They go back to the time of the backup:

- Hosts that were added to or removed from clusters
- DRS rules, resource pools and VM resource settings
- Storage policies
- VMs that were created, moved or deleted since then. They can appear as *orphaned* or be missing
- vCenter HA. Set it up again

Source for this page: "File-Based Backup and Restore" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## If the backup fails

| Problem | Check |
|---|---|
| Can't connect | From vCenter: DNS, firewall and port of the backup server |
| Login or write error | The account, the folder and its permissions |
| Fails with several vCenters | The connection limit of the server |
| A service isn't healthy | [Services](vcenter-outage.md#step-3-are-the-services-running) |

## See also

- [vCenter Outage](vcenter-outage.md)
- [vCenter backup and restore](../../products/vcenter/operations/backup-restore.md)
- [Runbooks](index.md)
