---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Read-only Unity XT diagnostic commands from Dell's Unisphere CLI guide: health states, alerts, SPs, drives, pools, LUNs, NAS, ports, replication and service data."
---
# Unity — Diagnostics

<div class="kb-summary">
Read-only Unity XT diagnostic commands from Dell's Unisphere CLI guide: system health, alerts and the event log, storage processors, drives and pools, LUNs and host access, NAS servers, ports, replication, performance metrics, and service information for Dell Support.

*Applies to: Unity XT*
</div>

![Unity — Diagnostics](../../../../../assets/storage-dell-unity-troubleshooting-diagnostics.svg)

## Before you begin

Commands and fields come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026). The
order of the steps is general advice. Nothing here was run on a real array.

- **Access:** a Unisphere account with the **Operator** role (view only) is enough for every command on this page
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely). Don't put a password on the command line
- **Gather first:** the exact error from the host or the Unisphere alert, the affected object (LUN, pool, NAS server,
  host), and when it started
- **Scope:** decide whether the problem is on the host side (paths, zoning, network) or on the array (SP, pool, drive)

!!! warning "Diagnose first; change nothing yet"
    Every command here only shows information. **Don't restart an SP, delete snapshots, or pause, fail over or fail
    back replication** to clear a symptom. During an outage, contact your incident lead and Dell Support before any
    change. A blank or failed result isn't a pass: check in Unisphere.

## Step 1 — Health and Alerts

```text
uemcli <switches> /sys/general show -detail                         # system health state and details
uemcli <switches> /event/alert/hist show -severity warning          # active alerts, warning and worse
uemcli <switches> /event/log show -fromTime "<YYYY-MM-DD HH:MM:SS>" -severity warning   # event log from a time
```

Read **Health state** and **Health details** first; the details line usually names the component. The alert and event
commands show up to 100 records; narrow them with `-fromTime` and `-toTime`.

| Health state | Meaning (Dell's guide) |
|---|---|
| OK (5) | Working correctly |
| OK BUT (7) | Working correctly, but there could be a problem |
| Degraded/Warning (10) | Working, but performance may not be optimum |
| Minor failure (15) | Performance degraded |
| Major failure (20) | Some or all functions may not be working |
| Critical failure (25) | Failed; data loss has happened |
| Non-recoverable error (30) | Completely failed |
| Unknown (0) | Status is unknown |

Alert **Severity** is one of `critical`, `error`, `warning`, `notice` or `info`.

## Step 2 — Storage Processors

```text
uemcli <switches> /env/sp show -detail      # spa and spb: Mode, Health state, Health details
uemcli <switches> /env/ssd show             # SP internal SSDs
uemcli <switches> /env/bat show             # batteries (physical arrays)
uemcli <switches> /env/ps show              # power supplies (physical arrays)
uemcli <switches> /env/fan show             # fans (physical arrays)
```

Both SPs should show `Mode = Normal` and **OK (5)**. Dell's guide lists, for example, **Degraded/Warning (10)** when an
SP's write cache is disabled or the SP is starting, and **Major failure (20)** when an SP has faulted, is missing or
isn't responding. An SP in Service mode also reports Degraded/Warning.

## Step 3 — Pools and Drives

```text
uemcli <switches> /stor/config/pool show -detail    # space, Alert threshold, Rebalancing, Health state
uemcli <switches> /stor/config/dg show              # drive groups
uemcli <switches> /env/disk show                    # every drive: Enclosure, Slot, Health state, Pool ID
uemcli <switches> /env/disk -pool <pool_id> show    # drives in one pool
uemcli <switches> /env/dae show                     # disk array enclosures
```

The Unisphere CLI guide has no rebuild-progress command. **Follow a drive replacement and rebuild in Unisphere**, and
don't expand the pool, add drives or upgrade while a drive or pool isn't OK. That last point is general safety advice.

## Step 4 — LUNs and Host Access

```text
uemcli <switches> /stor/prov/luns/lun -id <lun_id> show -detail   # LUN health and settings
uemcli <switches> /remote/host show                               # hosts
uemcli <switches> /remote/initiator show                          # FC and iSCSI initiators and their hosts
uemcli <switches> /remote/host/hlu -host <host_id> show           # LUNs the host can see, with LUN numbers
uemcli <switches> /net/iscsi/node show                            # iSCSI nodes (iSCSI hosts)
```

If the array side is OK but a host can't see a LUN, check the host side next: zoning, iSCSI sessions and multipathing.

## Step 5 — NAS Servers and File Systems

```text
uemcli <switches> /net/nas/server show -detail   # NAS servers: health and SP
uemcli <switches> /net/nas/if show               # NAS server interfaces
uemcli <switches> /net/nas/cifs show             # SMB servers
uemcli <switches> /net/nas/nfs show              # NFS settings
uemcli <switches> /stor/prov/fs show -detail     # file systems
uemcli <switches> /stor/prov/fs/nfs show         # NFS shares
uemcli <switches> /stor/prov/fs/cifs show        # SMB shares
uemcli <switches> /net/dns/config show
uemcli <switches> /net/ntp/server show
```

The guide has no command that lists client SMB or NFS sessions. Check client connections in Unisphere or on the clients.

## Step 6 — Ports and Interfaces

```text
uemcli <switches> /net/port/eth show      # Ethernet ports: Speed, MTU size, Health state
uemcli <switches> /net/port/fc show       # FC ports: WWN, Speed, Health state
uemcli <switches> /net/if show            # iSCSI and replication interfaces
uemcli <switches> /net/if/mgmt show       # management interface
```

## Step 7 — Replication

```text
uemcli <switches> /remote/sys show                     # replication connections to other systems
uemcli <switches> /remote/sys -id <id> verify          # test that the connection settings work
uemcli <switches> /prot/rep/session show -detail       # Health state, Sync State, Time of last sync, Sync status
```

`verify` only tests the connection settings. A session with **Degraded/Warning** health may have been paused or may
have failed over. **Don't resume, fail over or fail back** to clear it; find the cause with the storage team first.

## Step 8 — Performance

```text
uemcli <switches> /metrics/metric show -availability real-time                 # metric paths you can watch live
uemcli <switches> /metrics/value/rt -path <metric_path> show -interval 5        # live values every 5 seconds
uemcli <switches> /metrics/value/hist -path <metric_path> show -interval 300    # stored values (60, 300, 3600 or 14400)
```

For a longer look, use the Unisphere performance dashboards: busy periods, latency by LUN and pool, and SP use.

## Step 9 — Service Information for Dell Support

Ask Dell Support before you collect. Dell's guide says to use **service user credentials**.

| What | How (Dell's guide) |
|---|---|
| Service information | `/service/system collect -serviceInfo`, then `uemcli <switches> -download -d <folder> serviceInfo` |
| Configuration details | `uemcli <switches> -download -d <folder> config` (you can't restore the array from this file) |
| Core dumps | `/service/system/dump show` |

After `-download`, `-d` is the **folder on your computer**. Send files to Dell only the way the support case says.

## Where to Look

| What | Where |
|---|---|
| Health and its details | `Health state` and `Health details` in each object's `show` output |
| Alerts | `/event/alert/hist show`, or alerts in Unisphere |
| Event log | `/event/log show` |
| Replication state | `/prot/rep/session show -detail` |
| Remote logging | `/sys/rlog show` (the log server you send to) |
| Service information | Step 9 |

## Verify Resolution

- `/sys/general show -detail` shows **OK (5)**, or the health details you expected
- `/event/alert/hist show -severity error` shows no active alerts you can't explain
- Both SPs show `Mode = Normal` and OK (5)
- Every pool and drive shows OK (5) in Unisphere and in the CLI
- The affected host can reach the LUN or share without I/O errors
- Record what you found and what fixed it

---

## See also

- [Unity — Common Issues](../common-issues/)
- [Unity — Escalation](../escalation/)
