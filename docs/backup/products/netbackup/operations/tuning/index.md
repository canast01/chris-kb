---
tags:
  - netbackup
  - operations
  - performance
description: "Make NetBackup faster, one step at a time: job limits, media server limits, streams, client-side deduplication, buffers and duplication settings."
---
# NetBackup — Tuning

<div class="kb-summary">
Find what slows the backups down, then change one thing.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
q: "Do jobs wait\nin the queue?"
l: "Look at the\njob limits"
s: "Look at the client,\nnetwork and disk"
q -> l: "yes"
q -> s: "no, they are slow"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, read in December 2026. **Nothing was run on a real NetBackup server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** the RBAC Administrator role. Root on the servers for files
- **Changes:** **most settings here change all backups.** Write down the old value first
- **Method:** change **one** thing, look at a few nights, then decide. Cohesity says that the default values are right for most sites
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Paths:** commands are for Linux, in `/usr/openv/netbackup/bin/admincmd/`. On Windows, they are in `install_path\NetBackup\bin\admincmd\`

## Do Jobs Wait?

Several limits work together. **The lowest one wins.**

| Limit | Where | Default |
|---|---|---|
| Maximum jobs per client | **Host properties > Global attributes** | 1 |
| Maximum data streams, for one client | **Host properties > Client attributes** | See your server |
| Limit jobs per policy | Policy, **Attributes** | See your policy |
| Maximum concurrent jobs | Storage unit | See your storage unit |
| Media server job limit, new in 11.3 | **Host properties > Media server job limits** | No limit |
| Maximum jobs per second | **Host properties > Global attributes** | 0, no limit |

For VMware policies that find the machines by themselves, **Limit jobs per policy** counts only the search job. It doesn't limit how many machines are backed up at once. Use the VMware resource limits for that.

Source: [Concurrent jobs](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40155645-173916263), [Global attributes](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40147083-173916263), [VMware](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v85507179-174067130)

## Protect a Busy Media Server

New in 11.3: each media server has its own limit. A full server is skipped. If all are full, **the job waits, it doesn't fail**.

```bash
# Look
/usr/openv/netbackup/bin/admincmd/nbemmcmd -listsettings -machinename <media_server>
# Set. 0 means no limit
/usr/openv/netbackup/bin/admincmd/nbemmcmd -changesetting -machinename <media_server> -max_jobs_for_media_server <number>
```

It counts for new jobs at once, without a restart.

Source: [Media server job limits](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v174092357-173916263)

## Too Many Jobs at the Same Moment

If hundreds of jobs start when the window opens, set **Maximum jobs per second**. It spreads out the start of backups. It doesn't change how many run together, and it doesn't touch restores.

Or start the policies at different times. That needs no setting at all.

Source: [Global attributes](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40147083-173916263)

## Send Less Data

This often helps more than any buffer:

| What | Helps when |
|---|---|
| [Accelerator](../policies-lifecycles/index.md#accelerator) | Few files change between backups |
| Client-side deduplication | The network is slow, and the client has free CPU |
| [Synthetic fulls](../policies-lifecycles/index.md#synthetic-fulls) | The client is too busy for a full backup |

**Client-side deduplication** is off by default. Turn it on for each client in **Host properties > Client attributes > General**:

| Option | What happens |
|---|---|
| Always use the media server | Off. This is the default |
| Prefer to use client-side deduplication | On if the client can do it. If not, a normal backup runs |
| Always use client-side deduplication | On. If it fails, the job is tried again |

**A policy can override this setting.** Check it there too if a client doesn't do what you expect.

Source: [Client-side deduplication](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v27497507-173135000)

## Multiplexing, for Tape

Multiplexing writes several backups to one tape at the same time. It keeps a fast drive busy when the clients are slow.

- Set **Media multiplexing** in the schedule, from 1 to 32. **1 means off**
- The storage unit must allow it too, with **Maximum streams per drive**
- It can disturb some restores. For SQL Server, a multiplexed backup must be restored with one stripe

Source: [Schedule options](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14665406-173888470), [SQL Server](https://docs.cohesity.com/docs/netbackup/11.3/166028765-174067121-0/id-SF930820262-174067121)

## Buffers

!!! note "New in 11.3: no more touch files for this"
    Before 11.3, you made a file named `SIZE_DATA_BUFFERS` with the value. In 11.3, you set it with `bpsetconfig`. The upgrade moves your old value by itself. Old guides on the internet still show the file.

    Cohesity's own guides don't agree here. The deployment guide says `bpsetconfig`, but the Windows page of Administrator's Guide, Volume II still shows the file. **Ask support which one counts on Windows.**

The value is in bytes, in steps of 32 KB. For example, 256 KB is `262144`. **Test a restore after each change**, not only a backup.

Source: [Tuning settings](https://docs.cohesity.com/docs/netbackup/11.3/160052279-174078054-0/v162131907-174078054), [Direct I/O on Windows](https://docs.cohesity.com/docs/netbackup/11.3/24437881-174078088-0/v41275768-174078088)

## Faster Second Copies

**Lifecycle policies:** many small duplication jobs waste time. The default minimum is 8 GB for each job. Raise it only if you see many small jobs. See [the defaults](../policies-lifecycles/index.md#is-the-second-copy-really-there).

**Between two deduplication pools** in the same domain, NetBackup sends only the parts that are missing. This needs:

- at least one media server that both storages share
- **only** such shared servers in the target storage unit. If not, the job fails

**To slow the copies down**, so that they leave room on the line, there are two settings on the source storage server:

| Setting | File | Limits |
|---|---|---|
| `bandwidthlimit` | `agent.cfg` | All copy jobs together |
| `OPTDUP_BANDWIDTH` | `pd.conf` | Each job. Only counts if `bandwidthlimit` is 0 |

Source: [Optimized duplication](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v95643339-173135000), [Bandwidth](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v95642776-173135000), [SLP settings](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v84182756-173916263)

## See also

- [A Job Is Slow](../../troubleshooting/diagnostics/index.md#a-job-is-slow)
- [Policies and Lifecycle Policies](../policies-lifecycles/index.md)
- [Design Standards](../../architecture/design-standards/index.md#sizes)
