---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "Set up NSX backups, check that they work, and restore NSX Manager step by step when it is lost."
---
# NSX — Backup and Restore

<div class="kb-summary">
Set up NSX backups, check that they work, and restore NSX Manager when it is lost.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

**If NSX Manager is down, running traffic goes on.** You just can't change anything. So there's time to do a restore carefully.

!!! danger "Don't restore to undo a mistake"
    A restore takes the **whole** of NSX back to the time of the backup. Networks made later are gone. For a firewall mistake, use [saved drafts](procedures.md#undo-a-firewall-change).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "All three managers lost?"
a: "One lost: replace it.\nNo restore"
b: "Call support.\nChoose the backup"
c: "Turn off old managers"
e: "New manager, same version\nand same address"
f: "Restore"
g: "Add managers 2 and 3.\nTest. New backup"
q -> a: "no"
q -> b: "yes"
b -> c
c -> e
e -> f
f -> g
```

## Before you begin

- **Access:** *Enterprise Admin* in NSX, and the login for the backup server
- **Passphrase:** **without it, no backup can be restored.** Keep it, and all older ones, in a password vault
- **VCF:** if VCF manages NSX, follow the VCF guide for your version

## Set Up Backups

You need an SFTP server **outside** the systems that NSX protects, with a folder of its own for each NSX.

1. **System → Backup & Restore.** Click **Edit** under *SFTP Server*.
2. Enter the server, the port (usually 22), the folder, and the login. An SSH key is better than a password. The folder must exist, and can't be `/`.
3. Compare the **fingerprint** with the one the owner of the server gives you. Only then accept it.
4. Enter a **passphrase**, and put it in the vault **now**.
5. **Save**, then **Start Backup**. Wait for the result.
6. Click **Edit** under *Schedule*, and turn on **Recurring Backup**. Once a day is a good start.
7. *Detect NSX configuration change* also makes a backup after changes. It can make a lot of them, so watch the space.

!!! warning "Used the old command from this page?"
    An older version had a command with a typing mistake, so it couldn't work. A second one would have replaced the server settings with the schedule only. **Look at System → Backup & Restore**: is the server right, and is the last backup from today?

**Old backups aren't deleted by themselves.** Broadcom's script `nsx_backup_cleaner.py` does it. It's on the manager in `/var/vmware/nsx/file-store`, and runs on the backup server.

## Check the Backups

Every week:

- [ ] The last backup is good and from today
- [ ] The files are on the server, and there's enough space
- [ ] Someone else can also find the passphrase

Twice a year: do a test restore **in a separate network**. A backup that nobody has restored is only a hope.

With the API, read-only. It asks for the password:

```bash
CA=/path/to/nsx-ca.pem  # the CA that signed the manager's certificate
curl -sS --fail --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/cluster/backups/history" |
  jq '.cluster_backup_statuses[-3:]'
```

An empty list means there's no backup.

**Copy `get_backup_timestamps.sh` to another computer today.** It's in the same folder on the manager. It lists the backups on the server when no manager is left.

## One Manager Lost

**Don't restore.** The other two go on working. Remove the broken one and deploy a new one: **System → Appliances**. Wait until the cluster is *Stable* again before you do anything else.

## Two Managers Lost

Now nothing can be changed, but traffic goes on. **Call Broadcom support** before you restart or delete anything. It may be possible to repair the cluster without a restore.

## Restore NSX Manager

Only when the whole cluster is lost, or when support tells you to.

1. **Open a support case**, and keep it open until the end.
2. Choose the backup. Note its **version** and the **address or name** in the list. The newest one isn't always the right one.
3. **Turn off all old managers that still run.** Don't delete them.
4. Deploy **one** new manager:
    - the **same version** as the backup, including the build
    - if the list shows an IP address: **the same IP address**
    - if it shows a name: the same name, in small letters, and the manager must publish it. Otherwise the *Restore* button stays grey
5. Check DNS, time (NTP) and the network. They must be as before.
6. On the new manager: **System → Backup & Restore → Edit**. Enter the server and the **passphrase of that backup**. **Don't turn on the schedule.**
7. Select the backup, then **Restore**.
8. The manager restarts its services. Sign in again, and follow the questions it asks. It may ask you to confirm vCenter, or to run a step on a host.
9. Add the second and third managers when it asks for them.
10. Wait for **Restore Complete**.

**It failed?** The page shows the step. Broadcom says the cause can be temporary: **restart the manager, and the restore goes on**. There's no need to click *Retry*.

## Verify

- [ ] Three managers, cluster *Stable*
- [ ] vCenter, all hosts and all Edge nodes are connected
- [ ] Networks and rules made **after** the backup are made again
- [ ] BGP is `Established` on each Edge node
- [ ] Allowed traffic works, and blocked traffic is blocked
- [ ] The virtual IP and certificates are right
- [ ] The **schedule is on again**, and a new backup works

Nothing here was run on a production system.

## See also

- [NSX — Standard Procedures](procedures.md)
- [NSX — Install and Upgrade](install-upgrade.md)
- [NSX — Common Issues](../troubleshooting/common-issues.md)

Sources: [Restore a backup](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/backing-up-and-restoring-the-nsx-manager/restore-a-backup.html),
[Backing up NSX Manager](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/backing-up-and-restoring-the-nsx-manager.html),
[List the backups](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/backing-up-and-restoring-the-nsx-manager/list-the-available-backups.html)
