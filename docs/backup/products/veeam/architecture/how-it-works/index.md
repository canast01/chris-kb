---
tags:
  - veeam
  - architecture
description: "How Veeam Backup & Replication works: backup server, proxies, repositories, transport modes, backup chains, retention and the way of one backup."
---
# Veeam — How It Works

<div class="kb-summary">
What happens during a backup, and what does each part do?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: down
v: "Backup server:\nplans and controls"
h: "vCenter\nand ESXi"
p: "Proxy:\nreads, packs"
r: "Repository:\nstores"
c: "Second copy:\nother place"
v -> h: "makes snapshot"
h -> p: "changed blocks"
p -> r: "small, encrypted"
r -> c: "copy job"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## The Parts

| Part | What it does | If it fails |
|---|---|---|
| Backup server | Starts jobs, keeps settings and passwords | No jobs and no restores until it's back. The backups are still there |
| Configuration database | PostgreSQL or Microsoft SQL Server. Holds all settings | Restore it from the [configuration backup](../../operations/backup-restore/index.md#the-backup-server-itself) |
| Proxy | Reads data, makes it smaller, sends it on | Other proxies take over, if they can reach the data |
| Repository | Stores the backup files | **Backups on it are gone.** That's why you need a second copy |
| Mount server | Opens backups for file restores and Instant Recovery | Those restores don't work |
| Guest interaction proxy | Talks to Windows and Linux inside the VM | Databases and applications aren't prepared for the backup |

The backup server is also the first proxy. That's fine for a small site only.

**Two ways to run the backup server:** the *Veeam Software Appliance* (Linux, made and updated by Veeam), or your own Windows server.

## One Backup, Step by Step

1. The backup server starts the job, and picks a proxy and a repository
2. For databases and similar applications, Veeam prepares them inside the VM (*application-aware processing*)
3. vSphere makes a **snapshot** of the VM
4. The proxy asks which blocks changed since the last backup (*changed block tracking*, CBT), and reads only those
5. The proxy makes the data smaller, encrypts it if you want, and sends it to the repository
6. vSphere removes the snapshot
7. Veeam deletes restore points that are too old

## How the Proxy Reads the Data

| Mode | Needs | Good to know |
|---|---|---|
| Direct storage access | A proxy with its own path to the storage (SAN or NFS) | Fastest. **Never initialize the VMware disks in Windows on this proxy.** That destroys the datastore |
| Virtual appliance (HotAdd) | A proxy that is a VM, and can reach the same datastore | Good for most virtual sites |
| Network (NBD) | Only the network | Always works, but slower. Good from 10 Gbit/s |
| Backup from storage snapshots | A supported storage system | The VM's own snapshot is open for a short time only |

**Automatic** lets Veeam choose. That's the right start.

## Backup Files

| File | Content |
|---|---|
| `.vbk` | Full backup |
| `.vib` | Incremental backup |
| `.vrb` | From the old *reverse incremental* way. Not for new jobs in version 13 |
| `.vbm` | List of the files. Never locked, because Veeam updates it each time |

Version 13 makes separate files for each machine. The older format with one file for all machines is only kept for old jobs.

## How Long Backups Stay

- New jobs in version 13 count **days**, not restore points. The default is 7 days, and at least 3 restore points stay
- An old restore point can only go when no newer one needs it. So you'll often see **more points than you set**
- GFS keeps chosen full backups for weeks, months or years. **It doesn't make full backups.** Plan those in the job
- Data of deleted VMs stays forever, unless you turn on **Remove deleted items data after**. Use 7 days or more

## The Second Copy

| Way | How it works |
|---|---|
| Backup copy job, *immediate* | Copies each new restore point as soon as it's there |
| Backup copy job, *periodic* | Copies the newest restore point on a schedule |
| Capacity tier, *copy* | Sends each new backup to object storage |
| Capacity tier, *move* | Sends **old** backups to object storage. They're then only there. **This isn't a second copy** |
| Tape | Offline, so an attacker can't reach it |

## See also

- [Backup Methods and Job Settings](../../operations/backup-methods/index.md)
- [Design Standards](../design-standards/index.md)
- [Ports](../ports.md)
- [Integrations](../integrations/index.md)
