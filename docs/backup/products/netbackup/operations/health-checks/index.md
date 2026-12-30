---
tags:
  - netbackup
  - operations
description: "Daily, weekly and monthly checks for NetBackup: failed jobs, catalog backup, disk pools, copies, certificates and restore tests."
---
# NetBackup — Health Checks

<div class="kb-summary">
What to check each day, each week and each month.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
d: "Each day\n5 minutes"
w: "Each week"
m: "Each month"
h: "Twice a year:\nreal restore"
d -> w -> m -> h
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a role that may read jobs and storage. Root on the primary and MSDP server for the commands
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Run This Routine

On the primary server, each morning:

```bash
B=/usr/openv/netbackup/bin
$B/bpps -x                                             # services
/usr/openv/db/bin/nbdb_ping                            # database
$B/admincmd/bpdbjobs -summary -U                       # jobs
$B/admincmd/bperror -backstat -by_statcode -hoursago 24 -U
$B/admincmd/bperror -problems -hoursago 24 -U
$B/admincmd/nbdevquery -listdv -stype PureDisk -U      # MSDP volumes
$B/admincmd/bpimagelist -U -pt NBU-Catalog -hoursago 24
```

| Line | Good | Bad |
|---|---|---|
| `bpps` | A long list with `nbpem`, `nbjm`, `bpdbm` and `pbx_exchange` | One of them is missing |
| `nbdb_ping` | The database is alive | Anything else |
| `bperror -backstat` | Only status 0, and a few 1 | Other codes. See [Common Issues](../../troubleshooting/common-issues/index.md) |
| `nbdevquery` | Status `UP` | `DOWN` |
| `bpimagelist` | One catalog backup | An empty list |

You don't want to type this? The [script](../scripts/index.md#check-everything) checks most of it with the REST API.

## Each Day, in the Web UI

1. **Dashboard:** failed jobs, anomalies, malware, security risk
2. **Activity monitor > Jobs:** filter for failed jobs. Look for jobs that run much longer than usual
3. **Catalog backup:** did it work, and did the email arrive?
4. **Storage > Disk storage:** all pools are up, and less than 80% full. The 80% is a rule of thumb

**Anomalies show 0?** That's good, or the detection isn't running. Check once that it's on. See [View backup anomalies](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v149894961-173916263).

## Each Week

- [ ] List clients [without a new backup](../scripts/index.md#find-old-backups)
- [ ] Look at policies that are deactivated. Is there still a reason?
- [ ] Look at copies that wait: `nbstlutil report`
- [ ] On each MSDP server, look at the space and the queue:

```bash
/usr/openv/pdde/pdcr/bin/crcontrol --dsstat
/usr/openv/pdde/pdcr/bin/crcontrol --processqueueinfo
```

- [ ] Compare the client list with your list of servers. **A server that nobody added has no failed job**

## Each Month

- [ ] Restore a file from each kind of policy
- [ ] Verify some backups: **Catalog > Verify**
- [ ] Look for hotfixes and [security advisories](https://github.com/cohesity/SecAdvisory)
- [ ] Look at certificates: `nbcertcmd -listAllDomainCertificates`
- [ ] Look at who has the Administrator role
- [ ] Look at API keys that will expire soon
- [ ] Open the recovery package with [the passphrase test](../../deploy/index.md#6-protect-the-catalog)
- [ ] Look at how fast the storage grows. When will it be full?

## Twice a Year

- [ ] Restore a whole important system in a closed network, and measure the time
- [ ] Recover the catalog on a test server that can't reach the real one
- [ ] Check that an administrator really can't delete a locked backup

## When Something Is Wrong

| You see | Go to |
|---|---|
| A status code | [Common Issues](../../troubleshooting/common-issues/index.md) |
| A service that doesn't start | [Diagnostics](../../troubleshooting/diagnostics/index.md) |
| A full pool | [Storage](../procedures/index.md#storage) |
| Many deleted or strange backups | [After an attack](../backup-restore/index.md#restore-after-an-attack) |

## See also

- [Is the second copy really there?](../policies-lifecycles/index.md#is-the-second-copy-really-there)
- [Scripts](../scripts/index.md)
- [Procedures](../procedures/index.md)
- [Escalation](../../troubleshooting/escalation/index.md)
