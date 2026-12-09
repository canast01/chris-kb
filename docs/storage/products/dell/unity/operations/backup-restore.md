---
tags:
  - dell
  - operations
description: "Unity XT data protection: snapshots, schedules, what restore does, backup applications, NDMP and replication, with read-only CLI checks and a restore checklist."
---
# Unity — Backup & Restore

<div class="kb-summary">
Protecting Unity XT data: snapshots and schedules, what a snapshot restore does, backup applications, NDMP and replication, with read-only checks from Dell's Unisphere CLI guide and a restore checklist.

*Applies to: Unity XT*
</div>

![Unity — Backup & Restore](../../../../../assets/storage-dell-unity-operations-backup-restore.svg)

## Before you begin

Commands and Dell statements come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September
2026). The protection design and checklists are general advice. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for the checks. Creating snapshots or schedules needs the
  Storage Administrator role and an approved change
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](cli-reference.md#connect-safely)
- **Logging:** save each command and its output in the change record

!!! danger "A snapshot isn't a backup"
    Snapshots live in the same pool on the same array. If the pool or array is lost, the snapshots are lost too. Keep
    a tested backup on a **separate** system.

## Protection Methods

| Method | Protects against | Doesn't protect against |
|---|---|---|
| Snapshots | Deleted or damaged data on a working array | Loss of the pool or the array |
| Replication | Loss of the site or array (a copy on another array) | Damage that is replicated, such as deleted or encrypted data, unless the destination keeps older snapshots |
| Backup application (with or without array snapshots) | Most loss, if the backup is on separate storage and tested | Nothing restores faster than your tested restore process |
| NDMP backup of NAS file systems | Loss of file data, backed up by an NDMP application | Restores that were never tested |

Recovery times depend on your design and must be tested; this page doesn't give figures.

## Snapshots

```text
uemcli <switches> /prot/snap show                         # all snapshots
uemcli <switches> /prot/snap -source <resource_id> show   # snapshots of one LUN or file system
uemcli <switches> /stor/config/pool show -detail          # pool space: snapshots use pool space
```

To take a snapshot (a change; example shape from Dell's guide):

```text
uemcli <switches> /prot/snap create -source <resource_id> -name <snap_name> -keepFor 7d
```

`-keepFor` takes hours or days, such as `10h` or `7d`. A snapshot rule's `-access` makes snapshots a read-only
checkpoint (`ckpt`, the default) or read/write for SMB shares and NFS exports (`share`).

## Restoring from a Snapshot

!!! danger "Snapshot restore, detach and delete commands aren't on this page"
    According to Dell's guide, a restore **replaces everything** in the storage resource with the snapshot's
    contents. Unity automatically saves a snapshot of its current state first, but you still lose any writes after
    the snapshot you restore. **Get the data owner's approval and check which snapshot is correct** before any
    restore, and follow Dell's guide for your version.

What Dell's guide says before restoring a LUN:

- **Disconnect the host from the LUN first**: on Windows, disable the LUN in Device Manager (this may need a reboot);
  on Linux or UNIX, unmount it. Then restore, and enable and mount it again on the host
- To recover only some data, **attach** a snapshot to a host (`/prot/snap ... attach`) or use a read/write snapshot
  share, and copy what you need. This leaves the source unchanged

For file systems, recovering single files from a snapshot share or export is safer than restoring the whole file
system.

## Snapshot Schedules

A LUN or file system takes **one** schedule (`-sched <schedule_id>`). A schedule can have **several rules**, such as
hourly and daily, each with its own retention. See [Procedures](procedures.md#create-a-snapshot-schedule) for the
rule options.

```text
uemcli <switches> /sys/task/sched show    # schedules
uemcli <switches> /sys/task/rule show     # their rules
```

Example tiers (general advice; set them from your recovery objectives and pool space):

| Rule | Runs | Keep for |
|---|---|---|
| Hourly | `-type hoursinterval -every 1` | `-keepFor 24h` |
| Daily | `-type daysinterval -every 1 -at 2:00` | `-keepFor 7d` |
| Weekly | `-type weekdayslist -days sun -at 0:00` | `-keepFor 28d` |

Don't remove a schedule from a resource or delete a schedule without the data owner's approval: the resource would
stop getting snapshots.

## Backup Applications

Backup applications such as Veeam Backup & Replication and Commvault can use Unity snapshots during backups. The
setup steps, licences and permissions are in **each vendor's own documentation** for your versions; follow those. In
general:

- Give the backup application its own Unity account with the least role it needs, and check the array's certificate
- Check that the application deletes its own snapshots after each job. Snapshots left behind use pool space
- The backup is only as good as its last tested restore

## NDMP Backup (NAS File Systems)

NAS servers can serve NDMP so a backup application can back up file systems directly.

```text
uemcli <switches> /net/nas/ndmp show    # NDMP settings per NAS server
```

Turning NDMP on or off (`/net/nas/ndmp -server <nas_id> set -enabled ...`) is a change. Plan it with the backup team
and use `-passwdSecure` for the NDMP password. NDMP normally uses TCP port 10000; check your backup application's
documentation.

## Replication as DR Protection

```text
uemcli <switches> /remote/sys show            # connections to other systems
uemcli <switches> /prot/rep/session show      # sessions: Health state, Sync State, Time of last sync
```

!!! danger "Failover, failback, pause and sync aren't on this page"
    **Don't fail over, fail back, pause or sync from this page.** Make sure the copy you're leaving is stopped, or
    fully cut off from users and storage, before any failover. Losing contact with it doesn't prove this. Follow your
    DR plan, Dell's guide for your version, and contact Dell Support if you're not sure.

## Restore Validation

### After a restore

- [ ] `/sys/general show -detail` shows OK (5), with no new alerts
- [ ] The pool still has enough space after the restore
- [ ] The host can reach the LUN or file system again
- [ ] The application owner has checked the data (database check, application start-up, file test)
- [ ] The snapshot schedule is still assigned to the resource
- [ ] The restore is recorded: time, snapshot used, resource, engineer and owner sign-off

### Backup testing

| Activity | Suggested frequency (general advice) |
|---|---|
| Restore a LUN snapshot to a test host and check the data | Monthly |
| Recover files from a file system snapshot | Monthly |
| Restore from the backup application to a test system | Quarterly, or as your policy says |
| DR test of replicated resources, following the DR plan | At least yearly |

## Snapshot Capacity Management

```text
uemcli <switches> /stor/config/pool show -detail   # Remaining space, Alert threshold, Protection size used
```

**Don't delete snapshots just to free space.** Find out what's using the space and plan more capacity with the storage
team. If the pool is almost full, say it's urgent.

## Verify

- Every important LUN and file system has a schedule and a backup on separate storage
- The last restore test worked and is recorded
- Pools have room for the snapshots you keep

---

## See also

- [Unity — Procedures](../procedures/)
- [Unity — Health Checks](../health-checks/)
- [Unity — Common Issues](../../troubleshooting/common-issues/)
