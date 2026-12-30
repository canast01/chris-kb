---
tags:
  - veeam
  - architecture
description: "Design rules for Veeam: copies, sizing of server, proxy and repository, hardened repository, scale-out repository, retention, jobs and names."
---
# Veeam — Design Standards

<div class="kb-summary">
Our rules for a Veeam setup that survives a disk failure, a fire and an attack.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
vm: "Machines"
a: "Copy 1: same site,\nhardened repository"
b: "Copy 2: other site\nor cloud, locked"
t: "Restore test:\nSureBackup"
vm -> a
a -> b
a -> t
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Rules

1. **Three copies of the data, on two kinds of storage, one of them away from the site.** The original counts as one
2. **At least one copy that nobody can delete:** locked (*immutable*) or offline
3. **Test restores.** A green job doesn't prove that the machine starts
4. The backup server isn't a member of the production domain
5. The repository isn't on the same storage as the machines that it protects
6. The configuration backup goes to **another** server, and is encrypted

## Size

| Part | Processor | Memory | Disk |
|---|---|---|---|
| Backup server | 8 cores | 16 GB, better 20 GB, and 500 MB for each job that runs at the same time | Appliance: two disks of at least 240 GB |
| Proxy | 2 cores, and 1 more for every 2 more tasks | 2 GB, and 1 GB for each task | Less than 1 GB |
| Repository | Depends on the number of tasks | 4 GB, and 1 GB for each machine disk at the same time | Your calculation |

A *task* is one machine disk. Sources: [backup server](https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_backup_server.html), [proxy](https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_vmware_proxy.html), [repository](https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_backup_repo.html).

### How Much Space?

A rough start, for a machine with daily backups:

```text
one full backup   = data in use x 0.5          (packed; your data can be very different)
one incremental   = data in use x change per day x 0.5
space             = full backups x full + incrementals x incremental, and 20 % more
```

Example: 10 TB in use, 5 % change per day, 2 full backups and 14 incrementals: 2 x 5 + 14 x 0.25 = 13.5 TB. With 20 % more: **about 16 TB**. The factor 0.5 is only a guess. **Measure your own** after two weeks.

## Hardened Repository

This is a Linux server that locks backup files. It's the best first copy.

- Use a **physical** server with its own disks. An attacker who controls vSphere can delete a virtual one
- RAID 6 or 60, and the XFS file system. No NFS or SMB
- The easiest way: install it from the **Veeam Infrastructure Appliance** ISO. It needs no SSH
- It works with incremental backups that have regular full backups (*active* or *synthetic*)
- Set the lock time as long as your short-term retention. At least 7 days; more is better, because attackers often wait for weeks
- Protect the server's own remote control (iDRAC, iLO). **Someone with that access can wipe the disks**
- Set its clock correctly, and guard the time server. Veeam stops deleting if the clock jumps by more than 24 hours

## Scale-Out Repository

- **Performance tier:** fast disks for new backups. All locked extents need the same lock time
- **Capacity tier:** object storage. Choose **copy** to get a second copy, or **copy and move**
- **Archive tier:** for backups that you read once in three months or less. The restore takes hours
- Before you service an extent, use **Maintenance mode**. To stop using one, use **Seal extent**

Object storage adds some days to the lock time by itself (10 days, or 30 for Amazon S3, IBM, Google and 11:11). So the data costs a little longer than you set.

## Jobs

| Rule | Why |
|---|---|
| Put machines with the same needs in one job | One schedule and one retention for all |
| Choose machines by **tag** or folder | New machines are protected without a change to the job |
| Turn on application-aware processing for databases and domain controllers | Without it, the backup is like after a power cut |
| Keep the compression at **Optimal** | *High* needs twice the processor time, and restores are half as fast. *Extreme* needs much more again |
| Keep the health check on | It finds bad blocks in the newest restore point |
| Leave the block size alone | A new value only works after a new full backup |
| Encrypt every copy that leaves the site | Lost tapes and buckets are then useless to others |

## Names

`<site>-<type>-<class>-<schedule>`, for example `ath-vm-sql-daily`. For repositories: `<site>-<kind>-<number>`, for example `ath-hard-01`.

## Checklist

- [ ] Second copy in another place, and one copy that can't be deleted
- [ ] Configuration backup: encrypted, on another server, tested
- [ ] Free space: 20 % or more on each repository
- [ ] SureBackup job for the important machines
- [ ] MFA on, and the [hardening list](../../security/hardening/index.md) done
- [ ] Written down: who may restore, and in which order

## See also

- [How It Works](../how-it-works/index.md)
- [Hardening](../../security/hardening/index.md)
