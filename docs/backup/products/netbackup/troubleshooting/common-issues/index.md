---
tags:
  - netbackup
  - troubleshooting
description: "NetBackup status codes 1, 13, 41, 58, 59, 84, 96, 129, 156, 196, 2074, 5940 and more: what they mean and what to do."
---
# NetBackup — Common Issues

<div class="kb-summary">
The most common status codes, and what to do.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
j: "Failed job"
d: "Job details:\nlast lines"
c: "Status code"
p: "This page"
j -> d -> c -> p
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a role that may see jobs. Root on the hosts, for tests
- **Changes:** most steps only look. **Steps that change something say so**
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Start Here

1. **Activity monitor > Jobs**, open the job, **Details**. Read the last 20 lines
2. Look at the **child** job. The parent often only says that something failed
3. Did it ever work? What changed: password, firewall, name, version?
4. Does one client fail, or all on one media server, or all?
5. Let NetBackup explain the code:

```bash
/usr/openv/netbackup/bin/admincmd/bperror -S <code> -r
```

| Who fails | Look at |
|---|---|
| One client | The client, its network, its certificate |
| All clients of one media server | The media server and its storage |
| Everything | The primary server: services, disk space, database |

## Codes on This Page

| Code | Short meaning |
|---|---|
| [1](#status-1-partly-successful) | Some files are missing |
| [6](#status-6-the-backup-failed) | The backup failed, often a database |
| [13, 41](#status-13-and-41-waiting-for-the-client) | Waited too long for the client |
| [25, 58, 59](#status-25-58-and-59-no-connection) | No connection to the client |
| [84](#status-84-write-error) | Write error on the storage |
| [96](#status-96-no-free-tape) | No free tape |
| [129](#status-129-disk-is-full) | Disk is full |
| [156, 4287](#status-156-and-4287-snapshot-problem) | Snapshot problem |
| [196](#status-196-the-start-window-is-over) | The start window is over |
| [213](#status-213-no-storage-unit) | No storage unit |
| [2074, 2106](#status-2074-disk-volume-is-down) | Storage is down |
| [5940, 5962, 7654](#certificates-5940-5962-and-7654) | Certificates |

## Status 1: Partly Successful

The backup is there, but **some files are missing from it**. Often another program had them open.

1. In the job details, look for lines with `WRN` or `ERR`. They name the files
2. Does somebody need these files? Then fix it: use snapshots, or a backup agent for the database
3. If nobody needs them, such as temporary files, add them to the exclude list

**Don't just ignore status 1.** Important files can be missing for months. See [Status 1](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15096680-173888468).

## Status 6: The Backup Failed

A general message. The real reason is somewhere else:

- For databases: look at the log of the database tool, such as the RMAN output
- For VMware and cloud: look at the lines above the error in the job details

See [Status 6](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15096798-173888468).

## Status 13 and 41: Waiting for the Client

**Meaning:** 13 is *file read failed*. 41 is *network connection timed out*. Often the server waited, and nothing came.

1. Is the client very busy, or does it have millions of small files?
2. Does a firewall close quiet connections?
3. Look at the client's system log for disk errors
4. **Change:** raise the **Client read timeout** in **Hosts > Host properties > Timeouts**. The default is 300 seconds. Do it for the media server or client with the problem

A longer time hides a slow disk or a bad network. Look for the cause too. See [Status 13](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15096911-173888468), [Status 41](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15097395-173888468).

## Status 25, 58 and 59: No Connection

**Meaning:** 25 *cannot connect on socket*, 58 *can't connect to client*, 59 *access to the client was not allowed*.

1. Is the client running?
2. Test from the primary server **and** from the media server:

    ```bash
    /usr/openv/netbackup/bin/admincmd/bptestbpcd -client <client> -verbose
    ```

3. Do the names work, in both directions? This is the most common reason for 25:

    ```bash
    /usr/openv/netbackup/bin/bpclntcmd -hn <client>
    ```

    On the client: `bpclntcmd -pn`

4. Is port 1556 open, in both directions?
5. Does NetBackup run on the client? `bpps -x`
6. For 59: the client doesn't know this server. On the client, add a `SERVER = <name>` line in `/usr/openv/netbackup/bp.conf`. **Each media server that backs it up must be there**
7. Is the certificate good? See [below](#certificates-5940-5962-and-7654)

See [Status 25](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15097174-173888468), [58](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15097801-173888468), [59](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15097809-173888468).

## Status 84: Write Error

**On MSDP:**

1. Is the pool full, or is the volume down?
2. Are ports 10082 and 10102 open between the media servers?
3. Look at the storage messages: `bperror -disk -hoursago 24 -U`

**On tape:** clean the drive. If one tape fails in several drives, the tape is bad. If all tapes fail in one drive, the drive is bad.

See [Status 84](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15098227-173888468).

## Status 96: No Free Tape

```bash
/usr/openv/netbackup/bin/goodies/available_media
```

1. Look for tapes that are frozen, full, or in the wrong pool
2. Put new tapes in, and run an inventory of the library
3. Make a **scratch pool**. NetBackup then takes tapes from it by itself

**Don't expire old tapes just to get space** without asking their owner. See [Status 96](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15098482-173888468).

## Status 129: Disk Is Full

Follow [A pool is filling up](../../operations/procedures/index.md#storage). On MSDP, space comes back only after the queue has run. See [Status 129](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15098829-173888468).

## Status 156 and 4287: Snapshot Problem

**VMware:**

1. Does another backup of the same machine run now? Only one at a time works
2. Does the machine have old snapshots? NetBackup's own begin with `NBU_SNAPSHOT`. **Remove them in vSphere** only when no backup runs
3. Has the datastore free space?
4. Try a snapshot by hand in vSphere, with *quiesce*. If that fails, the problem is in the machine or VMware Tools
5. Does the account for vCenter still work?

**Windows:** run `vssadmin list writers`. A writer with an error needs its service, or the whole server, restarted.

See [Status 156](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v37089113-174067130), [Status 4287](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v114942769-173888468).

## Status 196: The Start Window Is Over

The job waited so long that its window closed. **It never started.**

1. Need the backup now? Start it by hand. A manual backup ignores the window
2. Find out why it waited: too many jobs, storage full, or a drive that was down
3. Make the window longer, or spread the jobs over the night

See [Status 196](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15099768-173888468).

## Status 213: No Storage Unit

NetBackup found no storage that it may use now.

1. Is the media server **deactivated**, after some maintenance?
2. Is the storage up?
3. Is *Maximum concurrent jobs* set to 0?
4. Is the storage unit *On demand only*, but the policy doesn't name it?

See [Status 213](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15100108-173888468).

## Status 2074: Disk Volume Is Down

NetBackup has marked the volume as down. **Status 2106** is the same for a whole storage server.

1. Why? `bperror -disk -hoursago 24 -U`
2. On the MSDP server: do the services run, and is there free space?

    ```bash
    /usr/openv/netbackup/bin/bpps -x
    /usr/openv/pdde/pdcr/bin/crcontrol --dsstat
    df -h
    ```

3. Fix the cause
4. Wait some minutes, and look again. **Change:** if it's still down:

    ```bash
    /usr/openv/netbackup/bin/admincmd/nbdevconfig -changestate -stype PureDisk -dp <pool> -dv PureDiskVolume -state UP
    ```

**Don't just set it up** without step 1. It goes down again. See [Status 2074](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v36157065-173888468), [Status 2106](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v53067057-173888468).

## Certificates: 5940, 5962 and 7654

| Code | Meaning | What to do |
|---|---|---|
| [5940](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v121738331-173888468) | A reissue token is needed | Make one, then ask for the certificate. See [the steps](../../security/authentication/index.md#certificates-between-hosts) |
| [5962](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v122370930-173888468) | The host has a new name | Revoke the old certificate, make a reissue token, ask for a new one |
| [7654](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v127121581-173888468) | The list of revoked certificates isn't valid | On this host: `nbcertcmd -getCRL` |

**Also check the clock.** If a host's time is wrong, its certificate isn't valid: `nbcertcmd -checkClockSkew`

## The Web UI Doesn't Open

1. On the primary server: `bpps -x`. Is `nbwmc` there?
2. Is the disk full? `df -h /usr/openv`
3. Does the database answer? `/usr/openv/db/bin/nbdb_ping`
4. Did it start some minutes ago? The web server needs time

## Not Here?

Look in the [Status Codes guide](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0), then in [Diagnostics](../diagnostics/index.md).

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
- [Escalation](../escalation/index.md)
