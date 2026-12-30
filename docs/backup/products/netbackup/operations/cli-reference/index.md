---
tags:
  - netbackup
  - operations
description: "NetBackup 11.3 commands for jobs, errors, policies, backups, restores, storage, tape, copies, certificates, logs and services."
---
# NetBackup — CLI Reference

<div class="kb-summary">
The commands that you need most, with links to the official pages.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
b: "bin/\nbackup, restore,\nlogs"
a: "bin/admincmd/\npolicies, jobs,\nstorage"
v: "volmgr/bin/\ntape"
p: "pdde/pdcr/bin/\ndeduplication"
b -> a -> v -> p
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root or a Windows administrator on the host. Some commands also need a web sign-in
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Where the Commands Are

| Folder (Linux) | What's in it |
|---|---|
| `/usr/openv/netbackup/bin/` | Backup, restore, logs, services, certificates |
| `/usr/openv/netbackup/bin/admincmd/` | Policies, jobs, images, storage |
| `/usr/openv/netbackup/bin/support/` | Tools for support cases |
| `/usr/openv/volmgr/bin/` | Tape drives and media |
| `/usr/openv/pdde/pdcr/bin/` | Deduplication, on the MSDP server |

To save typing:

```bash
export PATH=$PATH:/usr/openv/netbackup/bin:/usr/openv/netbackup/bin/admincmd:/usr/openv/netbackup/bin/support:/usr/openv/volmgr/bin:/usr/openv/pdde/pdcr/bin
```

**Sign in first** for commands about certificates and security: `bpnbat -login -logintype WEB`.

## Jobs and Errors

| Command | What it shows |
|---|---|
| `bpdbjobs -summary -U` | How many jobs run, wait and failed |
| `bpdbjobs -report -jobid <id> -all_columns` | Everything about one job |
| `bperror -backstat -hoursago 24 -U` | Results of the last day |
| `bperror -problems -hoursago 24 -U` | Warnings and errors |
| `bperror -disk -hoursago 24 -U` | Storage messages |
| `bperror -S 58 -r` | What a code means, and what to do |

More: [bpdbjobs](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14660746-173888470), [bperror](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14661397-173888470).

## Policies and Clients

| Command | What it does |
|---|---|
| `bppllist -allpolicies -U` | All policies |
| `bpplinfo <policy> -U` | Settings of one policy |
| `bpplsched <policy> -U` | Its schedules |
| `bpplclients -allunique -U` | All clients in policies |
| `bpplinclude <policy> -L` | What it backs up |
| `bpplinfo <policy> -modify -inactive` | **Changes:** turns the policy off |

More: [bpplinfo](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14664839-173888470), [bpplclients](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14664482-173888470), [bpplsched](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14665154-173888470).

## Backups and Restores

| Command | What it does |
|---|---|
| `bpimagelist -U -client <client> -hoursago 48` | Backups of one client |
| `bplist -C <client> -t <type> -l -R <path>` | Files in the backups |
| `bpbackup -i -p <policy> -s <schedule> -h <client>` | **Starts** a backup |
| `bprestore …` | **Writes files.** See [Backup and Restore](../backup-restore/index.md#restore-files) |
| `bpverify -pt Standard -hoursago 24 -p` | With `-p`: lists what it would check |
| `bpexpdate …` | **Deletes backups.** Use the web UI, it's safer |

More: [bpimagelist](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14662243-173888470), [bplist](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14663383-173888470), [bprestore](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14666184-173888470), [bpverify](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14668047-173888470).

## Storage

| Command | What it does |
|---|---|
| `bpstulist -U` | Storage units |
| `nbdevquery -listdp -U` | Disk pools |
| `nbdevquery -listdv -stype PureDisk -U` | MSDP volumes, up or down |
| `nbdevconfig -changestate -stype PureDisk -dp <pool> -dv PureDiskVolume -state UP` | **Changes:** sets the volume up |
| `crcontrol --dsstat` | Space on the MSDP server |
| `crcontrol --processqueueinfo` | Is the clean-up running? |
| `nbstlutil report` | Copies that wait |

More: [nbdevquery](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14669537-173888470), [nbdevconfig](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14669270-173888470), [nbstlutil](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14671124-173888470).

## Tape

| Command | What it does |
|---|---|
| `tpconfig -d` | Drives and robots |
| `vmquery -a -b` | All tapes, short |
| `vmquery -m <media_id>` | One tape |
| `/usr/openv/netbackup/bin/goodies/available_media` | Free, full and frozen tapes |

More: [tpconfig](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14672070-173888470), [vmquery](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14674451-173888470).

## Hosts, Network and Certificates

| Command | What it does |
|---|---|
| `nbemmcmd -listhosts` | All servers that the database knows |
| `bptestbpcd -client <client> -verbose` | Test the connection to a client |
| `bpclntcmd -hn <host>` | How this host resolves a name |
| `bpclntcmd -pn` | On a client: which name does the primary see? |
| `nbcertcmd -listCertDetails` | Certificate of this host |
| `nbcertcmd -hostSelfCheck` | Is my certificate revoked? |
| `nbcertcmd -checkClockSkew` | Is the time right? |

More: [bptestbpcd](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14667804-173888470), [bpclntcmd](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14660333-173888470), [nbcertcmd](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v119989639-173888470).

## Services, Database and Logs

| Command | What it does |
|---|---|
| `bpps -x` | Running NetBackup programs |
| `/usr/openv/db/bin/nbdb_ping` | Is the database alive? |
| `bpdbm -consistency 0` | Quick check of the catalog. 2 is the deepest, and slow |
| `vxlogview -o nbpem -t 00:20:00` | Log of one program, last 20 minutes |
| `nbsu` | Collects facts for support |
| `nbauditreport -sdate "<MM/DD/YY>"` | Who changed what |

More: [vxlogview](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14675155-173888470), [nbsu](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v48052827-173888470), [nbauditreport](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v38711607-173888470). All commands: [Commands Reference Guide](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0).

## See also

- [Scripts](../scripts/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
- [Procedures](../procedures/index.md)
