---
tags:
  - dell
  - operations
description: "Unity XT change procedures with documented uemcli syntax: readiness checks, LUNs and host access, snapshots and schedules, NAS servers, file systems, NFS shares and pool expansion."
---
# Unity — Procedures

<div class="kb-summary">
Unity XT change procedures with commands from Dell's Unisphere CLI guide: readiness checks, creating LUNs and giving hosts access, expanding LUNs, snapshots and snapshot schedules, NAS servers, interfaces, file systems and NFS shares, and expanding a pool.

*Applies to: Unity XT*
</div>

## Before you begin

Command syntax comes from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026). The
order of steps and the safety checks are general advice. Nothing here was run on a real array. **Check each command
against the guide for your OE version, or with `<object> <action> -help`, before you use it.**

- **Access:** an account with the **Storage Administrator** role for storage changes
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](cli-reference.md#connect-safely). Never type a password in the command
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first,
  and use an approved change window if it could interrupt service or change data or settings. This is a general safety
  rule
- **Logging:** save each command and its output in the change record

!!! danger "Deleting storage isn't covered here"
    This page has no commands that delete LUNs, file systems, shares, snapshots or NAS servers, or that remove host
    access. Those need their own approved plan, a confirmed backup, and the owner's sign-off.

## Change Readiness

Run these read-only checks before any change and save the output:

```text
uemcli <switches> /sys/general show -detail          # Health state OK (5)
uemcli <switches> /sys/general healthcheck           # Dell's full system health check
uemcli <switches> /env/sp show                       # spa and spb: Mode = Normal, OK (5)
uemcli <switches> /stor/config/pool show -detail     # target pool: OK (5), Remaining space, not rebalancing
uemcli <switches> /prot/rep/session show             # record every session's state
uemcli <switches> /event/alert/hist show -severity warning
```

Dell's guide says a system health check **must** pass before a software upgrade, and the upgrade fails if any component
is degraded.

| Item | Status | Notes |
|---|---|---|
| Health state OK (5); health check passed | | |
| spa and spb: Mode = Normal, OK (5) | | |
| Target pool OK, with enough space after the change | | |
| Replication sessions recorded and healthy | | |
| No unexplained critical or error alerts | | |
| Host and data owners told | | |

## Maintenance Window

!!! danger "A blank result isn't a pass"
    If a check fails, returns an error or shows nothing, stop and look in Unisphere. Don't treat it as healthy.

1. Agree on the change window and a way to go back with the host, app and data owners. Read Dell's guide and release notes for your exact version.
2. Run the readiness checks above. **Every check must work and look healthy.** If any of them fails, is blank or shows an error, stop and contact Dell support.
3. Check that every host can reach its storage through **both** storage processors.
4. Make sure there's a tested backup on a **separate** system. A snapshot on the same Unity isn't a backup.
5. Record the state of every replication session. Don't pause or resume any unless Dell's guide and the approved plan say to.
6. Follow the approved plan and Dell's guide. If anything unexpected happens, **stop, and don't restart anything**. Contact Dell support.
7. Use the checks below. If you can't confirm one, get help before you close the window.

## Post-Change Validation

- [ ] `/sys/general show -detail` shows OK (5), with no new alerts
- [ ] Both storage processors are `Mode = Normal` and OK (5)
- [ ] Pools and drives are OK (5), with enough free space
- [ ] Every replication session is healthy. If one is paused or has an error, **don't resume it yet**. Find the cause and check which copy is correct, or contact Dell support
- [ ] After an upgrade, `/sys/soft/ver show` shows the right version
- [ ] Every host can reach its storage through **both** storage processors
- [ ] The app and data owners have checked their systems

## LUNs: List and Inspect

```text
uemcli <switches> /stor/prov/luns/lun show
uemcli <switches> /stor/prov/luns/lun -id <lun_id> show -detail
uemcli <switches> /remote/host show                          # host IDs for host access
uemcli <switches> /remote/host/hlu -host <host_id> show      # LUNs a host can already see
```

## Create a LUN

How a LUN reaches a host (from Dell's Unisphere CLI guide):

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Pool"
n_b: "LUN"
n_c: "Host access"
n_d: "Host sees the LUN"
n_a -> n_b: "/stor/prov/luns/lun create"
n_b -> n_c: "-lunHosts at create, or -addHosts later"
n_c -> n_d: "rescan on the host"
```

Example from Dell's guide (shape only; use your own names and values):

```text
uemcli <switches> /stor/prov/luns/lun create -name "<lun_name>" -descr "<description>" \
    -pool <pool_id> -size <size> -thin yes
```

- `-size` takes a number with a unit, such as `100M`, `500G` or `2.4T`. Units are case-sensitive (`K`, `M`, `G`, `T`, `P`)
- To give hosts access when you create it, add `-lunHosts <host_id>[,<host_id>...]`
- Other options in Dell's guide include `-spOwner`, `-sched` (a snapshot schedule), `-dataReduction` and `-ioLimit`
- Check the result with `/stor/prov/luns/lun -id <lun_id> show -detail`

## Give Another Host Access to an Existing LUN

```text
uemcli <switches> /stor/prov/luns/lun -id <lun_id> set -addHosts <host_id>
```

!!! danger "Use `-addHosts`, not `-lunHosts`, on an existing LUN"
    Dell's guide says `-lunHosts` **must list every host that should keep access**. A host you leave out of the list
    loses access to the LUN. `-addHosts` adds hosts without changing the others. Removing access (`-removeHosts`)
    is a separate change that needs the LUN owner's approval.

Only give a LUN to more than one host if those hosts are a cluster that is built to share it.

## Expand a LUN

```text
uemcli <switches> /stor/prov/luns/lun -id <lun_id> set -size <new_larger_size>
```

Check the pool has the space first, and only make a LUN larger. Then grow the partition and file system on the host,
following the host's own procedure.

## Take a Snapshot

```text
uemcli <switches> /prot/snap create -source <lun_or_fs_id> -name <snap_name> -keepFor 7d
```

`-keepFor` takes hours or days, such as `10h` or `7d`. A snapshot on the same array **isn't a backup**: it's lost if the
pool or array is lost. Snapshots also use pool space.

## Host-Side Checks After Giving Access

These only show information:

```bash
# Linux
rescan-scsi-bus.sh          # from sg3_utils: looks for new devices
multipath -ll               # the new LUN should have paths through both SPs
```

```powershell
# Windows
Update-HostStorageCache
Get-Disk | Format-Table Number, FriendlyName, SerialNumber, Size, OperationalStatus
```

Bringing a disk online, initialising and formatting it **destroy anything on it**. Do that only on the new disk, after
matching its serial number or LUN ID with the storage team, and follow the host owner's procedure.

## NAS Servers: List and Inspect

```text
uemcli <switches> /net/nas/server show -detail
uemcli <switches> /net/nas/if show
uemcli <switches> /stor/prov/fs show
uemcli <switches> /stor/prov/fs/nfs show
uemcli <switches> /stor/prov/fs/cifs show
```

## Create a NAS Server

Example from Dell's guide (shape only):

```text
uemcli <switches> /net/nas/server create -name <nas_name> -sp spa -pool <pool_id>
```

Then give it a network interface (example from Dell's guide):

```text
uemcli <switches> /net/nas/if create -server <nas_id> -port <port_id> -addr <ip_address> \
    -netmask <netmask> -gateway <gateway>
```

Find port IDs with `/net/port/eth show`. Check the address isn't already in use before you add it.

For SMB, the NAS server joins Active Directory (`/net/nas/cifs create ... -domain <domain> -username <user>
-passwdSecure`). Plan that with the AD team; see [Authentication](../security/authentication.md).

## Create an NFS File System and Share

```text
uemcli <switches> /stor/prov/fs create -name <fs_name> -server <nas_id> -pool <pool_id> \
    -size <size> -type nfs
uemcli <switches> /stor/prov/fs/nfs create -name <share_name> -fs <fs_id> -path / \
    -defAccess na -rwHosts <host_id>
```

Keep `-defAccess na` (no access for hosts that aren't listed) and list the hosts that need access. By default, host
lists are IDs of hosts registered with `/remote/host`. See
[Access Control](../security/access-control.md#nfs-share-access) for the access levels.

## Move a NAS Server to the Other SP

`/net/nas/server -id <nas_id> set -sp {spa | spb}` moves a NAS server to the other storage processor. **Clients can
lose access while it moves.** Treat it as a disruptive change: check the other SP is `Mode = Normal` and OK (5), agree
a window with the share owners, and follow Dell's guidance for your OE version.

## Create a Snapshot Schedule

A schedule is made of rules. Creating a rule with a new `-schedName` also creates the schedule. Example shape from
Dell's guide:

```text
uemcli <switches> /sys/task/rule create -schedName <schedule_name> -type daysinterval -every 1 -at 2:00 -keepFor 7d
uemcli <switches> /sys/task/sched show                                   # find the schedule ID
uemcli <switches> /stor/prov/luns/lun -id <lun_id> set -sched <sched_id>
```

| `-type` | Runs | Other options |
|---|---|---|
| `hoursinterval` | Every 1–24 hours | `-every`, `-at` minutes past the hour |
| `hourslist` | At listed hours | `-hours` (0–23), `-at` minutes |
| `daysinterval` | Every 1–31 days | `-every`, `-at <HH>[:MM]` |
| `weekdayslist` | On listed weekdays | `-days mon,tue,...`, `-at <HH>[:MM]` |
| `monthdayslist` | On one day of the month | `-days` (1–31), `-at <HH>[:MM]` |

Plan the pool space that the kept snapshots will use.

## Expand a Pool

```text
uemcli <switches> /env/disk -unused show       # drives not in use
uemcli <switches> /stor/config/dg show         # drive groups
uemcli <switches> /stor/config/pool -id <pool_id> show -detail
```

Example shape from Dell's guide (physical arrays):

```text
uemcli <switches> /stor/config/pool -id <pool_id> extend -diskGroup <dg_id> -drivesNumber <n> -storProfile <profile_id>
```

- Dell's guide warns that without `-storProfile` the operation may fail if the number of drives doesn't match the default
  RAID configuration
- Plan the drive count with Dell or your design. Treat drives added to a pool as permanent
- Don't expand a pool while it, or any drive, isn't OK (5)
- After expanding, the pool may rebalance data; watch `Rebalancing` in `/stor/config/pool show -detail`

## Verify

- The Post-Change Validation checks above pass
- The new or changed object shows the expected settings in `show -detail`
- Hosts or clients can use the storage, and the owner has confirmed it

---

## See also

- [Unity — Health Checks](../health-checks/)
- [Unity — CLI Reference](../cli-reference/)
- [Unity — Common Issues](../../troubleshooting/common-issues/)
