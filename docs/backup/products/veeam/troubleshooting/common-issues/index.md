---
tags:
  - veeam
  - troubleshooting
description: "Fix common Veeam problems: snapshots, CBT, guest processing, no proxy, NFC and network errors, full repository, slow jobs, SureBackup and offload."
---
# Veeam — Common Issues

<div class="kb-summary">
Find your problem, see the likely cause, and fix it.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: down
q: "What does the\njob log say?"
a: "Snapshot, CBT:\nlook in vSphere"
b: "Guest, VSS, access:\nlook in the VM"
c: "Proxy, NFC, network:\nports and names"
d: "Space, file, SMB:\nrepository"
q -> a
q -> b
q -> c
q -> d
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Operator to look and to start jobs. Some repairs need rights in vCenter
- **Changes:** see each section. **Never delete backup files or snapshot files by hand** to repair something
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## First Steps

1. Right-click the job > **Statistics**. Click the machine with the red mark, and read the **first** error
2. Did it work yesterday? **What changed?** Updates, passwords, firewall, network
3. One machine or all? One: look at that machine. All: look at the proxy, repository, vCenter or password
4. **Retry** once. If it fails again, continue here

| You see | Go to |
|---|---|
| `CBT data is invalid` | [CBT](#cbt-data-is-invalid) |
| A snapshot stays, or *consolidation needed* | [Snapshot](#snapshot-stays-on-the-vm) |
| The VM hangs for a moment | [VM hangs](#vm-hangs-at-the-end-of-the-backup) |
| `Access is denied` or `VSSControl` | [Guest processing](#guest-processing-fails) |
| `Unable to allocate processing resources` | [No proxy](#unable-to-allocate-processing-resources) |
| `NFC storage connection is unavailable` | [NFC](#nfc-storage-connection-is-unavailable) |
| `The specified network name is no longer available` | [SMB share](#smb-share-loses-the-connection) |
| No space | [Repository is full](#repository-is-full) |
| The job is slow | [Slow job](#job-is-slow) |

## CBT Data Is Invalid

Veeam then reads the whole disk and compares it. The backup is good, but slow.

- **Once:** nothing to do. It often comes after a power failure or a move of the VM
- **Each night:** first remove old snapshots of the VM. Then reset CBT as Broadcom describes. Veeam's page: [KB1113](https://www.veeam.com/kb1113)

After the reset, the next run reads everything again. It doesn't write a new full backup.

## Snapshot Stays on the VM

It can fill the datastore, so repair it **today**.

1. Make sure that **no job uses this VM**
2. In vCenter: right-click the VM > **Snapshots > Consolidate**
3. If it says that a file is locked: a proxy may still hold the disk. Look at the settings of each proxy VM. Is there a disk with the name of **another** VM?
4. Remove this disk from the proxy. **Don't select "Delete files from datastore".** That would delete the disk of the real VM
5. Consolidate again

Source: [KB1775](https://www.veeam.com/kb1775). Not sure? Call VMware support before you remove anything.

## VM Hangs at the End of the Backup

vSphere, not Veeam, removes the snapshot. During that time the VM can stop for a moment ([KB1681](https://www.veeam.com/kb1681)).

**Test:** make a snapshot by hand, wait as long as a backup takes, and remove it. The same pause? Then it's vSphere or the storage.

- Remove old snapshots
- Back up this VM at a quiet time, and lower the number of parallel tasks
- Datastore on **NFS 3**: with HotAdd, the proxy must run on the same host as the VM. Otherwise use network mode for this VM
- Use backup from storage snapshots, if your storage can do it

## Guest Processing Fails

In the job: **Guest Processing > Test Now** shows which step fails.

| Message | Cause | Fix |
|---|---|---|
| `Access is denied` | The account isn't an administrator in the VM. Or it's a **local** account other than `Administrator`: Windows blocks those from the network | Use a domain account in the local group *Administrators* ([KB3225](https://www.veeam.com/kb3225)) |
| `Failed to prepare guest for freeze, wait timeout` | Windows needed too long | Is the VM very busy? Start with a restart of the VM at a quiet time ([KB1377](https://www.veeam.com/kb1377)) |
| `There is not enough space on disk` | A disk in the VM is full | Free at least 1 GB on each disk |
| Can't connect | Firewall | See [Ports](../../architecture/ports.md) |

Look at Windows itself, in the VM:

```text
vssadmin list writers
```

Each writer should say **Stable** and **No error**. For one with an error, restart its service, or the VM.

!!! warning "Don't just turn guest processing off"
    The job is green then, but a database may not start after a restore, and its logs aren't cut any more.

## Unable to Allocate Processing Resources

No proxy can do this job ([KB1857](https://www.veeam.com/kb1857)).

1. Is every proxy online? Right-click > **Rescan**
2. Is a proxy fixed to one transport mode that doesn't fit this VM? Set **Automatic**, and allow the failover to network mode
3. Does the job allow only one proxy? Allow more
4. Does the proxy say **Out of date**? Update it

## NFC Storage Connection Is Unavailable

The proxy can't read from the ESXi host ([KB1198](https://www.veeam.com/kb1198)). The most common cause is **DNS**. Test **from the proxy**:

```powershell
Resolve-DnsName <esxi_host>
Test-NetConnection <esxi_host> -Port 902
```

Both fine? Then check the rights of the vCenter account, and whether another program locks the VM's files.

## Repository Is Full

1. **Backup Infrastructure > Backup Repositories**: how much is free?
2. Stop jobs that aren't important
3. Then follow [Space on a repository](../../operations/procedures/index.md#space-on-a-repository)

**Don't delete files in the folder**, and don't use **Delete from disk** in a hurry. Locked backups can't be deleted before their date: you need more disks or another repository.

## SMB Share Loses the Connection

`The specified network name is no longer available`: Windows lost the connection to the share ([KB1735](https://www.veeam.com/kb1735)). Look at the network and at the storage's own log.

Better for the long term: a real Linux or Windows server as the repository, or NFS. An SMB share isn't a good place for backups.

## Job Is Slow

The job statistics show **Bottleneck**. That part is the slowest one:

| Bottleneck | Meaning | What helps |
|---|---|---|
| Source | Reading from the storage | Better transport mode. Did it fall back to `[nbd]`? |
| Proxy | Processor of the proxy | More processors or another proxy. Compression back to *Optimal* |
| Network | The way between proxy and repository | Faster network. Is a traffic rule limiting it? |
| Target | Writing to the repository | Fewer parallel tasks, faster disks, a file system with *fast clone*: XFS on Linux, ReFS on Windows |

One part is always the slowest. It's only a problem if the job takes too long.

## Instant Recovery Doesn't Start

1. Is there enough space on the mount server? Memory of the VM and 200 MB at least
2. Can the ESXi host reach the mount server? See [Ports](../../architecture/ports.md)
3. In vCenter, is the datastore `VeeamBackup_<server>` **inaccessible**? Restart the **Veeam vPower NFS Service** on the mount server, but **only if no other Instant Recovery is running**
4. vSphere 8 or later, and disks on vVols? This doesn't work. Restore the entire VM

## SureBackup Fails

1. After an upgrade: open the virtual lab, and click through the wizard once
2. Does the machine need another one, such as a domain controller? Put that in the **application group**
3. Slow start? Raise the time in **Startup Options**
4. Look at the screen of the machine: **Statistics** > right-click the failed VM > **Start**. It then stays on, until you choose **Stop**

## Copy Job or Offload Doesn't Finish

- After an upgrade to 13, the first run can be **as big as a full backup**. Let it finish
- Is there a time window that's too short?
- **Object storage:** does the secret key still work, and is port 443 open from the server that sends the data?
- *Move* only takes **closed** chains. Without regular full backups, nothing ever moves

## Backup Server Doesn't Start

1. Is the disk full? That's the most common reason
2. Windows: are **PostgreSQL** (or SQL Server) and **Veeam Backup Service** running? Start the database first
3. Look at the newest lines in the log. See [Diagnostics](../diagnostics/index.md#2-where-the-logs-are)
4. Still nothing: [open a case](../escalation/index.md) as Severity 1

**Your backups aren't lost.** In the worst case, build a new server and restore the [configuration backup](../../operations/backup-restore/index.md#get-it-back).

## Solved?

- [ ] The job ran again and ended with **Success**
- [ ] No snapshot is left on the VM
- [ ] You know the cause, and wrote it down

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
