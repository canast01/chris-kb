---
tags:
  - netbackup
  - operations
description: "Start a backup by hand, restore files, folders and VMware machines, use instant access, and recover the NetBackup catalog after a disaster."
---
# NetBackup — Backup and Restore

<div class="kb-summary">
Get files and machines back. And what to do when the primary server itself is lost.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
q: "What is lost?"
f: "A file or folder"
v: "A virtual machine"
p: "The primary server"
rf: "Restore files"
rv: "Recover the machine,\nor start it from backup"
rp: "Recover the catalog first"
q -> f -> rf
q -> v -> rv
q -> p -> rp
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a role that may restore on this client. For the catalog: root on the primary server
- **Changes:** **restores write data.** Restore to a different place first, unless you are sure
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Start a Backup by Hand

**Protection > Policies**, select the policy, then **Manual backup**. Choose the schedule and the clients.

From the primary server:

```bash
/usr/openv/netbackup/bin/bpbackup -i -p <policy> -s <schedule> -h <client>
```

A manual backup ignores the start window. It doesn't work if the policy is deactivated.

## Restore Files

1. **Recovery > Regular recovery > Start recovery**
2. Choose the policy type, the source client and the destination client
3. Choose the dates, or **Use backup history** to pick one backup
4. Select files and folders
5. Choose the place. **Restore everything to a different location** is the safe choice
6. Leave **Allow overwrite** off, unless you want to replace files
7. Start it, and watch the job in the **Activity monitor**

**You should see** status 0. Status 1 means that some files are missing: read the job details.

**From the command line,** first look at what is there. The first command lists the backups of 30 days, the second the files:

```bash
/usr/openv/netbackup/bin/admincmd/bpimagelist -U -client <client> -hoursago 720
/usr/openv/netbackup/bin/bplist -C <client> -t <type> -l -R /etc/hosts
```

`<type>` is a number: 0 is Standard (Linux and UNIX), 13 is MS-Windows. Dates use the format of your system.

Then restore to another folder. A small file tells NetBackup how to change the path:

```bash
echo 'change /etc to /var/tmp/restore/etc' > /usr/openv/netbackup/logs/user_ops/rename.txt
/usr/openv/netbackup/bin/bprestore -C <client> -D <client> -t <type> \
  -R /usr/openv/netbackup/logs/user_ops/rename.txt -L /usr/openv/netbackup/logs/user_ops/restore.log \
  -w /etc/hosts
```

!!! warning "Without `-R`, files go back to where they were"
    Test with one small file. NetBackup accepts log files only in its own folders, unless you allow others with `BPCD_ALLOWED_PATH`. See [bprestore](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14666184-173888470).

## Restore a VMware Machine

1. **Workloads > VMware**, and click the machine
2. **Recovery points**: choose the day and the backup
3. **Recover > Restore virtual machine**
4. To keep the old machine, change the **name, folder or resource pool**
5. Choose the datastore, and check the options
6. NetBackup checks sign-in, space and paths. Solve what it reports
7. **Start recovery**, then watch **Restore activity**

Before you turn the machine on: take it off the network, if the old one still runs. More: [Recover a full machine](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v130722426-174067130).

**One file from a machine:** the policy needs *Enable file recovery from VM backup*. Then use the same page, and choose files instead of the machine.

## Start a Machine From the Backup

**Instant access** starts the machine in minutes, straight from the backup storage. It needs a backup on MSDP or on Direct-IO storage.

1. On the recovery point: **Recover > Create instant access virtual machine**
2. Check the network, and whether the machine should turn on
3. Work with it. It's slower than usual
4. To keep it, move it to a real datastore with vSphere Storage vMotion
5. When you're done, delete the instant access machine in NetBackup

More: [Instant access](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v131832474-174067130). There's also [instant recovery with nbrestorevm](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v75834622-174067130) for the command line. **Shut down the old machine first**, or two machines have the same address.

## Restore After an Attack

1. **Stop.** Take the attacked systems off the network. Call your security team
2. Stop backups from expiring: [put a hold on them](../procedures/index.md#keep-a-backup-longer)
3. Find the last clean backup. Look at **Detection and reporting > Malware detection** and **Anomaly detection**
4. Scan before you restore: choose **Scan for malware before recovery**
5. Restore into a network that is cut off
6. Check there. Then change passwords, and only then go live

NetBackup hides backups with malware from the selection. You can allow them. Do it only to save files into a closed network. See [Recover from malware-affected images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v152075890-173916263).

## Recover the Catalog

Use this when the primary server is lost.

**You need:**

- [ ] The recovery file and the `.drpkg` package from your network share
- [ ] The passphrase of **that** package. A newer passphrase doesn't open an older package
- [ ] The **same name** for the new server, and the same NetBackup version
- [ ] The storage with the catalog backup
- [ ] Your KMS keys, if you use NetBackup's key server

**Steps:**

1. Install the operating system. Give it the old name
2. Start the NetBackup installer. This time, answer **Yes** to disaster recovery. Give the package and the passphrase. **A silent installation can't do this**
3. Sign in to the web UI. Set up the storage that holds the catalog backup
4. **Settings > NetBackup catalog recovery.** Choose the recovery file
5. Recover the whole catalog, or only the image files. **The whole catalog also brings back the old devices.** If the hardware is new, take only the image files
6. Restart NetBackup:

```bash
/usr/openv/netbackup/bin/bp.kill_all
/usr/openv/netbackup/bin/bp.start_all
```

7. Restore a test file. Then activate the policies

!!! danger "No client backups before the catalog is back"
    A backup that runs too early can write over data that the old catalog still needs.

More: [Recover the entire catalog](https://docs.cohesity.com/docs/netbackup/11.3/15179611-174078183-0/id-SF970148111-174078183) and [requirements](https://docs.cohesity.com/docs/netbackup/11.3/15179611-174078183-0/v127047627-174078183). If you lost the passphrase: [article 100033743](https://support.cohesity.com/s/article/article-100033743).

**Only one catalog file is needed?** Restore it to a **different place**, never over the original. See [Restore files from a catalog backup](https://docs.cohesity.com/docs/netbackup/11.3/15179611-174078183-0/v95649668-174078183).

## Prove That It Works

| How often | What |
|---|---|
| Each month | Restore a file from each kind of policy |
| Twice a year | Restore a whole important system in a closed network, and measure the time |
| Once a year | Recover the catalog on a test server that can't reach the real one |

## See also

- [Procedures](../procedures/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Encryption](../../security/encryption/index.md)
