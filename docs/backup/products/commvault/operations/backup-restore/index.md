---
tags:
  - commvault
  - operations
description: "Restore files, folders and VMware machines with Commvault, run a machine from the backup, recover after an attack, and recover the CommServe."
---
# Commvault — Backup and Restore

<div class="kb-summary">
How to get files, machines, and the CommServe itself back.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
q: "What is lost?"
f: "Files"
v: "A machine"
c: "The CommServe"
fr: "Restore files\nto another folder"
vr: "Out of place,\nor Live recovery"
cr: "LiveSync,\nor DR backup"
q -> f -> fr
q -> v -> vr
q -> c -> cr
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a role with restore rights on the server or machine. For the CommServe: root on the new server
- **Changes:** **a restore writes data.** *In place* overwrites what is there now
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Before Each Restore

- [ ] Which data, and from which day?
- [ ] Is there an attack? Then go to [After an attack](#restore-after-an-attack) first
- [ ] Is there enough space at the target?
- [ ] Restore to **another place** first, if you have the time

## Restore Files

1. **Protect > Files**, then the **Files** tab. Open the server
2. **Subclients** tab, menu of the subclient, **Restore**
3. Choose the files or folders
4. **Destination:** the server, and a **new folder**
5. Start it, and watch **Monitor > Jobs**
6. Let the owner check the files. Then move them

More: [Restore files](https://documentation.commvault.com/11.44/software/performing_file_server_restores.html).

**The first copy is broken?** Choose **Change source**, and take another copy.

## Restore a VMware Machine

1. **Protect > Virtual machines**, then the **Virtual machines** tab. Open the machine
2. **Recovery points:** choose the day, then **Restore**
3. Choose the way:

| Way | What it does | Use it when |
|---|---|---|
| **Full virtual machine, out of place** | Makes a new machine beside the old one | You want to look first. **Our normal choice** |
| **Full virtual machine, in place** | **Overwrites the old machine** | The old one is surely lost |
| **Live recovery** | Starts the machine from the backup, and copies the data while it runs | It must run again in minutes |

4. For *out of place*: new name, host, datastore. Take a network that is cut off
5. **Validate restored VMs** starts the machine and checks that the login screen comes
6. **Submit**

More: [Restore vSphere machines and files](https://documentation.commvault.com/11.44/software/restore_vmware_vsphere_data_full_vms_files_or_disk_files.html).

!!! danger "Two machines with the same name and address"
    Shut down the old machine before the new one gets a network. If not, both answer, and users write to the wrong one.

**Only one file from a machine?** Use the same way, and choose files instead of the full machine.

## Test a Machine Without Restoring It

**Live mount** runs a machine straight from the backup. It's temporary. Use it for tests, not for work.

1. Same page, choose the day, then **Live mount**
2. Choose a host, and a network that is cut off
3. Look, test, and end it

ESXi must reach the MediaAgent or access node. More: [Live recovery and live mount](https://documentation.commvault.com/11.44/software/run_vmware_vsphere_vms_from_backup_live_recovery_or_live_mount.html).

## Restore After an Attack

1. **Stop.** Take the attacked systems off the network. Call your security team
2. Protect the backups: check that nobody is changing plans, storage or users. Look at **Monitor > Audit trail**
3. Find the last clean backup. [Threat Scan](https://documentation.commvault.com/11.44/software/configuring_threat_scan.html) can help: [how to use it](../../security/cyber-resilience/index.md#threat-scan). It has its own license
4. Restore into a network that is cut off
5. Check there. Change all passwords. Only then go live

## Recover the CommServe

!!! danger "Never go back to a VM snapshot of the CommServe"
    Commvault warns that this can lose data. Use the DR backup or LiveSync. See [CommServe recovery](https://documentation.commvault.com/11.44/commcell-console/commserve_recovery.html).

### Prepare it now, not on that day

1. **Manage > Maintenance > DR backup (Daily) > Edit**
2. Export to a **share of its own**, on another system, that the new server can reach. Not to the local disk, not to `\\server\e$`, not to the installation folder
3. Add a **copy in the cloud**: Commvault's Cloud Services portal, or cloud storage
4. The export **isn't encrypted by itself**. So give very few people access to the share
5. Make a full backup each day, and some differential ones between
6. Write down, outside Commvault: the CommCell ID, the release with its maintenance release, the server's name, and where your encryption keys are

More: [DR backup settings](https://documentation.commvault.com/11.44/software/configuration_of_disaster_recovery_dr_backups.html) and [the export folder](https://documentation.commvault.com/11.44/software/configuring_local_drive_or_network_share_as_export_destination_for_disaster_recovery_dr_backups.html).

### With LiveSync

Switch over to the second CommServe. See [LiveSync](https://documentation.commvault.com/11.44/software/commserve_livesync_for_high_availability_disaster_recovery.html). Test it twice a year: a [test failover](https://documentation.commvault.com/11.44/software/verifying_disaster_readiness.html) doesn't touch the real server.

### With the DR backup, on Linux

1. **Stop the services on the old CommServe,** if it still runs. Two at the same time do harm
2. Install the new server with the **same release and maintenance release**, or a newer one. The same goes for its SQL Server
3. Copy the **newest `SET_` folder** from the share to the new server's own disk
4. On Windows Web Servers of their own, stop IIS with `iisreset /stop`
5. On the new server, as root, in the `Base64` folder of the installation:

    ```bash
    ./CSRecoveryAssistant.sh -operation Recovery \
      -dbdumplocation "/DRBackup/<SET_folder>" \
      -dbfilelocation "/var/opt/commvault/Instance001/commvaultDB" \
      -dblogfilelocation "/var/opt/commvault/Instance001/commvaultDB"
    ```

    **This replaces the databases on this server.** Your folders can be different

6. Start the services, here and on the Web Servers:

    ```bash
    commvault -all start
    commvault -all list
    ```

7. Check: people can sign in, MediaAgents are online, one **restore** works
8. Then let backups run again

**This is normal afterwards:** job numbers jump up. The deduplication databases are in maintenance for some time, while Commvault compares them with the CommServe.

More: [Recovery Assistant for Linux](https://documentation.commvault.com/11.44/commcell-console/recovering_commserve_database_using_recovery_assistant_tool_for_linux.html), [the steps after it](https://documentation.commvault.com/11.44/software/commserve_recovery_using_disaster_recovery_dr_backups.html).

**Nobody can download the DR backup from the portal?** There's an [emergency request](https://documentation.commvault.com/11.44/software/commserve_recovery_manager_promotion_request.html). You need the CommCell ID.

## Prove That It Works

| How often | What |
|---|---|
| Each month | Restore files, and one machine into a closed network |
| Twice a year | Restore a whole important system, and measure the time |
| Once a year | Recover the CommServe on a test server that can't reach the real one |

## See also

- [Workloads](../workloads/index.md)
- [Procedures](../procedures/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Encryption](../../security/encryption/index.md)
