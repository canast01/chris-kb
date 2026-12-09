---
tags:
  - dell
  - operations
description: "Commonly used uemcli commands for managing Dell Unity storage systems. Unity is a dual-controller mid-range array supporting both block (SAN) and file..."
---
# Unity — CLI Reference

<div class="kb-summary">
Commonly used `uemcli` commands for managing Dell Unity storage systems. Unity is a dual-controller mid-range array supporting both block (SAN) and file (NAS) workloads.

*Applies to: Unity XT*
</div>

![Unity — CLI Reference](../../../../../assets/storage-dell-unity-operations-cli-reference.svg)

---

## Before you begin

Command details come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026). The rest
is general safety advice. Check the guide for your Unity OE version. Nothing here was run on a real array.

!!! danger "Always name the array with `-d`"
    Without `-d`, `uemcli` uses the saved default system, or **`127.0.0.1` (your own computer) if there isn't one**.
    Older commands with paths such as `/stor/config/lun`, `/nas/server`, `/prac/alert`, `/sys/sw` or `/env/health`
    **don't exist in Dell's guide**. Don't use them.

## Command Format

```text
uemcli [<switches>] <object> [<qualifiers>] <action> [<qualifiers>]
```

| Part | What it means |
|---|---|
| **Switches** | How to connect, including `-d <array>` |
| **Object** | A path such as `/stor/prov/luns/lun` or `/net/nas/server` |
| **Qualifiers** | The exact item, such as `-id sv_1` or `-name LUN01` |
| **Action** | What to do: `show`, `create`, `set` or `delete`. **To change settings it's `set`, not `modify`; there's no `list` action** |

Help is built in: `uemcli -d <array> / -help` lists every object, and `<object> -help` or `<object> <action> -help` shows
that object's actions and options.

## Connect Safely

| Switch | What it does |
|---|---|
| `-d` | Names the array. **Always include it** |
| `-u` | User name, such as `Local/admin` for a local account |
| `-securePassword` | Asks for the password instead of taking it on the command line. **Use this instead of `-p`** |
| `-sslPolicy reject` | Rejects unknown certificates. **Use this in scripts** |
| `-sslPolicy interactive` | Asks what to do with an unknown certificate. This is the default |
| `-sslPolicy accept` or `store` | **Accepts unknown certificates automatically, so don't use it** |
| `-saveUser` | Saves the user name and password for that array and port in your local lockbox. Protect that account |
| `-default` | Saves a default array. **You still need `-d` every time** |
| `-noHeader` | Hides the array address and port lines above the output |
| `-t` | Logs out after this many idle seconds (default 600) |

Dell's examples put the password in the command (`-p`). **Don't copy that.** Other people, shell history or logs may
be able to see it. Check an unknown certificate with the array's owner **in another way** before you accept it; you can
import a checked certificate with `uemcli -certImport <file>`.

## Read the Health State

Most `show` output has a **Health state** line with a code in brackets:

| Health state | Meaning (Dell's guide) |
|---|---|
| OK (5) | Working correctly |
| OK BUT (7) | Working correctly, but there could be a problem |
| Degraded/Warning (10) | Working, but performance may not be optimum |
| Minor failure (15) | Performance degraded; fix at some point |
| Major failure (20) | Some or all functions may not be working; fix now |
| Critical failure (25) | Failed; data loss has happened; fix now |
| Non-recoverable error (30) | Completely failed |
| Unknown (0) | Status is unknown |

## Check Status

These commands only show information. Replace `<switches>` with your approved connection options, **including
`-d <array>`**. Add `-detail` for every field, or `-output csv` for scripts.

### System, Software and Support

```text
uemcli <switches> /sys/general show -detail      # model, serial number, health state
uemcli <switches> /sys/soft/ver show             # installed and candidate Unity OE versions
uemcli <switches> /sys/time show
uemcli <switches> /sys/lic show                  # licences
uemcli <switches> /sys/support/connectivityservices show   # Dell Technologies Connectivity Services
uemcli <switches> /sys/support/esrsc show        # Centralized ESRS (older set-ups)
uemcli <switches> /net/ntp/server show
uemcli <switches> /net/dns/config show
```

Example from Dell's guide (`/sys/general show -detail`, first lines):

```text
1:    System name             = demo
      Model                   = Unity 300
      Product serial number   = demo
      Auto failback           = on
      Health state            = OK (5)
      Health details          = "The system is operating normally."
```

### Alerts and Events

```text
uemcli <switches> /event/alert/hist show                          # alert history
uemcli <switches> /event/alert/hist show -state Active_Manual     # alerts you must mark inactive by hand
uemcli <switches> /event/log show -fromTime "2026-12-01 00:00:00" # event log, 100 records at a time
```

`/event/alert/hist -id <alert> ack` acknowledges an alert. That changes the alert record, so treat it as a change.

### Hardware

```text
uemcli <switches> /env/sp show -detail     # storage processors (spa, spb)
uemcli <switches> /env/disk show           # drives; add -unused to see unused drives
uemcli <switches> /env/dpe show            # disk processor enclosure
uemcli <switches> /env/dae show            # disk array enclosures
uemcli <switches> /env/ps show             # power supplies
uemcli <switches> /env/fan show
uemcli <switches> /env/bat show            # batteries
uemcli <switches> /env/ssd show            # SP internal SSDs
```

### Pools and Drives

```text
uemcli <switches> /stor/config/pool show -detail   # pools: total, used and free space, health
uemcli <switches> /stor/config/dg show             # drive groups
uemcli <switches> /env/disk -pool <pool_id> show   # drives in one pool
```

### LUNs and Hosts

```text
uemcli <switches> /stor/prov/luns/lun show                 # LUNs
uemcli <switches> /stor/prov/luns/lun -id <lun_id> show -detail
uemcli <switches> /stor/prov/luns/group show               # consistency groups
uemcli <switches> /remote/host show                        # hosts
uemcli <switches> /remote/initiator show                   # FC and iSCSI initiators
uemcli <switches> /remote/host/hlu -host <host_id> show    # LUNs a host can see, with their LUN numbers
```

Example from Dell's guide (`/stor/prov/luns/lun show -detail`, first lines):

```text
1:    ID                             = sv_1
      Name                           = AF LUN 1
      Storage pool ID                = pool_1
      Health state                   = OK (5)
      Size                           = 21474836480 (20.0G)
      Thin provisioning enabled      = yes
```

### File (NAS)

```text
uemcli <switches> /net/nas/server show           # NAS servers
uemcli <switches> /net/nas/if show               # NAS server interfaces
uemcli <switches> /net/nas/cifs show             # SMB (CIFS) servers
uemcli <switches> /net/nas/nfs show              # NFS settings per NAS server
uemcli <switches> /stor/prov/fs show             # file systems
uemcli <switches> /stor/prov/fs/nfs show         # NFS shares
uemcli <switches> /stor/prov/fs/cifs show        # SMB shares
uemcli <switches> /quota/config show             # quota settings
```

### Network

```text
uemcli <switches> /net/if/mgmt show       # management interface
uemcli <switches> /net/if show            # iSCSI and replication interfaces
uemcli <switches> /net/port/eth show      # Ethernet ports
uemcli <switches> /net/port/fc show       # Fibre Channel ports
uemcli <switches> /net/iscsi/node show
```

### Snapshots and Replication

```text
uemcli <switches> /prot/snap show                         # snapshots
uemcli <switches> /prot/snap -source <resource_id> show   # snapshots of one resource
uemcli <switches> /sys/task/sched show                    # snapshot schedules
uemcli <switches> /remote/sys show                        # replication connections to other systems
uemcli <switches> /prot/rep/session show                  # replication sessions
```

Example from Dell's guide (`/prot/rep/session show`, first lines):

```text
1:    Name                 = MyRep1
      Session type         = block
      Synchronization type = manual
      Sync State           = idle
      Health state         = OK (5)
```

### Performance

```text
uemcli <switches> /metrics/metric show                                   # metric paths
uemcli <switches> /metrics/value/rt -path <metric_path> show -interval 5  # real-time values
uemcli <switches> /metrics/value/hist -path <metric_path> show -interval 300
```

Real-time `-interval` and historical intervals (60, 300, 3600 or 14400 seconds) are listed in the guide.

## Make Changes

Use Unisphere or Dell's guide for changes. Each object's `create`, `set` and `delete` options are in the guide and in
`<object> <action> -help`. Some changes interrupt hosts or delete data. Follow [Procedures](procedures.md), check the
impact first, and use an approved change window.

| Task | Object (Dell's guide) |
|---|---|
| Pools | `/stor/config/pool create` / `set` / `delete` |
| LUNs and host access | `/stor/prov/luns/lun create` / `set` (host access options) / `delete` |
| Hosts and initiators | `/remote/host`, `/remote/initiator` |
| NAS servers | `/net/nas/server create` / `set` / `delete` |
| File systems and shares | `/stor/prov/fs`, `/stor/prov/fs/nfs`, `/stor/prov/fs/cifs` |
| Snapshots | `/prot/snap create`, schedules under `/sys/task/sched` |
| Replication | `/remote/sys create`, `/prot/rep/session create` / `set` / `failover` / `failback` |
| Software upgrade | `/sys/soft/ver` (prepare candidate), `/sys/upgrade create` |

## Collect Data for Dell Support

| What | How (Dell's guide) |
|---|---|
| Service information | `/service/system collect -serviceInfo`, then `uemcli <switches> -download -d <folder> serviceInfo`. Use service user credentials, and ask Dell Support first |
| Configuration details | `uemcli <switches> -download -d <folder> config`. Use service user credentials. Save it after major changes. **You can't restore the array from this file** |
| Core dumps | `/service/system/dump show` |

After `-download`, `-d` is the **folder on your computer** for the file. The array is still named by the `-d` in `<switches>`.

## Verify

- `uemcli -d <array> ... /sys/general show` returns the array's own name and serial number, not `127.0.0.1`
- The certificate was checked and `-sslPolicy reject` is used in scripts
- No password is on the command line or in shell history
- Every command you use is in Dell's guide for your Unity OE version

---
## See also

- [Unity — Procedures](../procedures/)
- [Unity — Scripts](../scripts/)
- [Unity — Health Checks](../health-checks/)
