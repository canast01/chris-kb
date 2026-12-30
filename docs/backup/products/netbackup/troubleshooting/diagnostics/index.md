---
tags:
  - netbackup
  - troubleshooting
description: "Find the cause of a NetBackup problem: job details, connection tests, waiting jobs, logs, log levels, nbsu and vxlogview."
---
# NetBackup — Diagnostics

<div class="kb-summary">
How to find the cause when the status code isn't enough.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
a: "1. Job details"
b: "2. Connection test"
c: "3. Services, disk,\ndatabase"
d: "4. Logs"
e: "5. Support"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on the hosts
- **Changes:** tests only read. **Higher log levels fill the disk.** Set them back afterwards
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## 1. The Job

```bash
/usr/openv/netbackup/bin/admincmd/bpdbjobs -report -jobid <job_id> -all_columns
/usr/openv/netbackup/bin/admincmd/bperror -U -jobid <job_id> -hoursago 24
```

Or read the details in the web UI. **Read from the first error down**, not only the last line.

## 2. The Connection

From the primary **and** from the media server:

```bash
/usr/openv/netbackup/bin/admincmd/bptestbpcd -client <client> -verbose
/usr/openv/netbackup/bin/bptestnetconn -a -H <client>
/usr/openv/netbackup/bin/bpclntcmd -hn <client>
```

On the client: `bpclntcmd -pn`. It shows which name the primary server sees. If it differs from the name in the policy, there's your problem.

More: [bptestbpcd](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14667804-173888470), [bptestnetconn](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v32448751-173888470).

## 3. The Primary Server

```bash
/usr/openv/netbackup/bin/bpps -x
/usr/openv/db/bin/nbdb_ping
df -h /usr/openv
/usr/openv/netbackup/bin/admincmd/nbemmcmd -listhosts
/usr/openv/netbackup/bin/bpdbm -consistency 0
```

The last one checks the catalog. Level 0 is quick. **Level 2 can take hours**, so run it when no backups run.

## A Job Waits

Open the job details. The reason is in the text. Common ones:

| Reason | What to look at |
|---|---|
| Limit of jobs for the storage unit | *Maximum concurrent jobs* |
| Limit of jobs for the policy or client | Settings of the policy, and of the client |
| No drive is free | Tape drives that are down, and long jobs |
| The media server isn't active | Somebody deactivated it |
| The disk pool is down | [Status 2074](../common-issues/index.md#status-2074-disk-volume-is-down) |

**Nothing starts at all?** Check that the policies are active, and that `nbpem` and `nbjm` run.

## A Job Is Slow

1. Compare it with an old, fast job of the same policy
2. Look in the job details, in the `bptm` line about **waiting for buffers**. As a rule of thumb:

    | It waited for | The slow part is |
    |---|---|
    | *full buffer* | The **source**: client, its disk, or the network |
    | *empty buffer* | The **storage** |

3. Is it a full backup, while you expected an incremental one? For VMware, a crash of the ESXi host resets the change list. The next backup reads everything
4. Is the deduplication clean-up running? `crcontrol --processqueueinfo` shows *Busy*

## 4. Logs

| Kind | Where | How to read |
|---|---|---|
| Unified (`nbpem`, `nbjm`, `nbemm` and others) | `/usr/openv/logs` | Only with `vxlogview` |
| Legacy (`bpcd`, `bpbkar`, `bptm`, `bpbrm` and others) | `/usr/openv/netbackup/logs/<name>` | Any editor. **The folder must exist first** |

**Unified:**

```bash
/usr/openv/netbackup/bin/vxlogview -p 51216 -o nbpem -t 00:20:00
/usr/openv/netbackup/bin/vxlogview -p 51216 -o nbjm -b "<MM/DD/YY HH:MM:SS>" -e "<MM/DD/YY HH:MM:SS>"
```

**Legacy.** Which folder on which host?

| Host | Folders |
|---|---|
| Client | `bpcd`, `bpbkar` |
| Media server | `bpcd`, `bpbrm`, `bptm` |
| Primary server | `bprd`, `bpdbm`, `bpjobd` |

Make the folders:

```bash
/usr/openv/netbackup/logs/mklogdir -create
```

This makes a folder for each program. **From now on, they all write logs.** For one problem, make only the folders you need, by hand.

**Higher level:** **Hosts > Host properties**, the host, **Edit > Logging**. Go up, repeat the problem **once**, then go back at once. More: [Log levels](https://docs.cohesity.com/docs/netbackup/11.3/86063237-174078192-0/v40600920-174078192), [Logging properties](https://docs.cohesity.com/docs/netbackup/11.3/86063237-174078192-0/v40147442-174078192).

!!! warning "Watch the disk"
    Level 5 can write many gigabytes per hour. If `/usr/openv` is full, NetBackup stops. See [Log size](https://docs.cohesity.com/docs/netbackup/11.3/86063237-174078192-0/v105294016-174078192).

## 5. Collect Facts

```bash
/usr/openv/netbackup/bin/support/nbsu
```

`nbsu` only reads. It writes one `.tgz` file. Or use **Help > Log collection** in the web UI: it collects from several hosts. See [nbsu](https://docs.cohesity.com/docs/netbackup/11.3/15179611-174078183-0/v35823955-174078183) and [Log collection](https://docs.cohesity.com/docs/netbackup/11.3/15179611-174078183-0/v109287746-174078183).

**The files hold host names, addresses and user names.** Send them only to Cohesity.

## See also

- [Tuning](../../operations/tuning/index.md)
- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
- [CLI Reference](../../operations/cli-reference/index.md)
