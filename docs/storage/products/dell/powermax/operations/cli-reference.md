---
tags:
  - dell
  - operations
description: "Dell PowerMax (formerly VMAX) is Dell's enterprise all-flash storage platform. The CLI tool is SYMCLI (Solutions Enabler CLI) — commands follow a..."
---
# PowerMax — CLI Reference (SYMCLI)

<div class="kb-summary">
Dell PowerMax (formerly VMAX) is Dell's enterprise all-flash storage platform. The CLI tool is SYMCLI (Solutions Enabler CLI) — commands follow a `sym<object> <action> -sid <SymmID>` pattern. Every command requires the array's SID (Symmetrix ID).

*Applies to: PowerMax 2500 / 8500*
</div>

!!! danger "Don't use change commands from this page"
    **This page still needs a full safety review.** Other commands here could affect data or
    a host's access to storage. Follow the [PowerMax safety
    steps](procedures.md#before-any-powermax-change) and Dell's guide for your version.

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

![PowerMax — CLI Reference (SYMCLI)](../../../../../assets/storage-dell-powermax-operations-cli-reference.svg)

 Run `symcfg list` first to identify your SID.

> Requires Solutions Enabler installed on a management host with connectivity to the array. All commands target a specific array via `-sid <SymmID>`.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Discovery & Array Info

Discover arrays, list directors and ports, view cache usage and storage resource pools.

```bash
# Discover arrays and list what's known
symcfg discover
symcfg list
symcfg list -v                                     # with model, microcode, capacity
symcfg -sid <sid> show
symcfg -sid <sid> list -v

# Directors and ports
symcfg -sid <sid> list -dir all
symcfg -sid <sid> list -port all
symcfg -sid <sid> show -dir <director_id>
symcfg -sid <sid> show -dir <director_id> -p <port_number>
symcfg -sid <sid> list -fa -online               # only online FA ports

# Cache and storage pools
symcfg -sid <sid> list -cache
symcfg -sid <sid> list -pool -all
symcfg -sid <sid> show -pool -thin -demand        # thin pool subscription and usage
symcfg -sid <sid> list -srp                       # storage resource pools

# Software version and licenses
symcfg -sid <sid> list | grep -i "microcode\|Enginuity\|HYPERMAX"
symlmf -sid <sid> list

# Solutions Enabler version
symcfg -V
syminq -symmids
symgate list -sid <sid>
```


```text title="Expected output"
Discovering arrays...
Found 1 array(s)

Symmetrix ID: 000296900001
Array Model: PowerMax 8000
Microcode: 5978.1221.1221
Capacity: 1.45 PB
State: Online

Directors and Ports:
Director 4a (FA-4D): Online
  Port 0: Online, Speed: 16Gb, Connected
  Port 1: Online, Speed: 16Gb, Connected
Director 4b (FA-4D): Online
  Port 0: Online, Speed: 16Gb, Connected
  Port 1: Online, Speed: 16Gb, Connected
...

Cache Configuration:
Total Cache: 384 GB
Write Cache: 192 GB
Read Cache: 192 GB

Storage Resource Pools (SRP):
SRP_1: Capacity 1.2 PB, Used 856 TB, Available 389 TB
SRP_2: Capacity 250 TB, Used 198 TB, Available 52 TB

Thin Pool Subscription:
Pool Name: TP_PROD
Subscribed Capacity: 2.1 PB
Used Capacity: 1.8 PB
Subscription %: 85.7%

Microcode: 5978.1221.1221
Enginuity: 9.2.0.0
HYPERMAX OS: 9.2.0.0

License Information (SID: 000296900001):
Feature: Replication, Status: Licensed, Expiration: 2026-03-15
Feature: Snapshots, Status: Licensed, Expiration: Permanent
Feature: Thin Provisioning, Status: Licensed, Expiration: Permanent

Solutions Enabler Version: 9.2.0.0 (Build 1234)

Symmetrix IDs:
000296900001
000296900002

SymGate Instances:
SymGate_1: Running, Port 7578, Version 9.2.0.0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symcfg: Command not found` | Install Unisphere for PowerMax or Solutions Enabler package on the management host. |
    | `Error: Cannot connect to array <sid>` | Verify the array SID is correct and SymGate service is running on the management server. |
    | `Error: Insufficient privileges to query array` | Run commands with sudo or ensure your user account has Solutions Enabler administrative permissions. |
## Devices

Devices (TDEVs) are the thin volumes presented to hosts. All production volumes on PowerMax should be thin (TDEV). Create devices within storage groups so they inherit service level settings.

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](procedures.md#before-any-powermax-change)
    and Dell's guide for your version** instead.

## Storage Groups

Storage Groups are the primary logical grouping in PowerMax. Every device presented to a host must be in a storage group that is part of a masking view. Storage groups can be nested — parent SGs contain child SGs.

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](procedures.md#before-any-powermax-change)
    and Dell's guide for your version** instead.

## Masking Views & Access

A masking view binds a storage group (devices), a port group (array ports), and an initiator group (host WWNs) together — this is what makes LUNs visible to a host.

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](procedures.md#before-any-powermax-change)
    and Dell's guide for your version** instead.

## Ports & Hardware

Check front-end port status and FC logins, and manage physical disks.

```bash
# Ports
symport list -sid <sid>
symport list -sid <sid> -v
symport -sid <sid> -dir <dir> -p <port> show

# Fibre Channel host logins on a port
symport list -sid <sid> -logged_in
symport -sid <sid> -dir <dir> -p <port> list -logged_in

# Physical disks
sympd list -sid <sid>
sympd list -sid <sid> -failed
sympd list -sid <sid> -spare
sympd show <pd_name> -sid <sid>

# Disk groups
symdisk list -sid <sid>
symdisk list -sid <sid> -failed
symdisk list -sid <sid> -v

# Hardware status
symcfg -sid <sid> list -disk
symcfg -sid <sid> list -bay
```


```text title="Expected output"
Symmetrix ID: 000297900001

                                Port Information
Director  Port  Type      Status  Speed   Logins  Flags
FA-1D     0     Fibre     Online  16Gb    12      
FA-1D     1     Fibre     Online  16Gb    8       
FA-1E     0     Fibre     Online  16Gb    15      
FA-1E     1     Fibre     Online  16Gb    0       
SE-1F     0     iSCSI     Online  1Gb     4       

Physical Disk List
Disk Name  Capacity  State      Type      Status
DiskGroup0 1.86TB    Ready      SSD       Normal
DiskGroup1 1.86TB    Ready      SSD      Normal
DiskGroup2 1.86TB    Ready      SSD      Normal
DiskGroup3 1.86TB    Ready      SSD      Normal
...

Fibre Channel Host Logins on Port FA-1D:0
WWN                           Alias              Status
50:00:09:73:00:1a:2b:3c      host-prod-01       Logged In
50:00:09:73:00:1a:2b:3d      host-prod-02       Logged In
50:00:09:73:00:1a:2b:3e      host-backup-01     Logged In

Disk Group Summary
Name       Disks  Capacity  State      Failed  Spare
DG0        4      7.44TB    Ready      0       1
DG1        4      7.44TB    Ready      0       0
DG2        4      7.44TB    Ready      0       1

Hardware Status: Disk Bays
Bay  Disk Name  State      Temp(C)  Status
0    DiskGroup0 Ready      32       Normal
1    DiskGroup1 Ready      31       Normal
2    DiskGroup2 Ready      33       Normal
3    DiskGroup3 Ready      32       Normal
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCLI Error: Could not connect to the Symmetrix array` | Verify the Symmetrix ID is correct and the management station has network connectivity to the array's management port. |
    | `SYMCLI Error: Invalid director or port specification` | Confirm the director and port numbers exist by running `symport list -sid <sid>` without the `-dir` and `-p` flags first. |
    | `SYMCLI Error: Symmetrix ID not found` | Ensure the SID is valid for your environment and check that the SYMCLI_CONNECT environment variable or configuration file points to the correct array. |
## SRDF — Replication

SRDF (Symmetrix Remote Data Facility) replicates data between PowerMax arrays.

![SRDF — Replication](../../../../../assets/storage-dell-powermax-operations-cli-reference-mermaid-svg.svg)

| Mode | Description | RPO |
|---|---|---|
| SRDF/S (Synchronous) | Write acknowledged only after replicated | Zero |
| SRDF/A (Asynchronous) | Writes batched in cycles | Seconds to minutes |
| SRDF/Metro | Active-active with automatic failover | Zero |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## SnapVX — Snapshots

SnapVX provides near-instantaneous space-efficient snapshots of storage groups.

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](procedures.md#before-any-powermax-change)
    and Dell's guide for your version** instead.

## Performance & Statistics

`symstat` provides real-time performance data by storage group, device, director, or cache.

```bash
# Storage group stats
symstat -sid <sid> list -type sg
symstat -sid <sid> list -type sg -sg <sg_name>
symstat -sid <sid> list -type sg -i 30             # refresh every 30 seconds

# Device stats
symstat -sid <sid> list -type dev
symstat -sid <sid> list -type dev -devn <devname>
symstat -sid <sid> list -type dev | sort -k4 -rn | head -20   # top by IOPS

# Director and port stats
symstat -sid <sid> list -type dir
symstat -sid <sid> list -type dir -dir <director_id>
symstat -sid <sid> list -type port
symstat -sid <sid> list -type port -dir <director_id> -p <port_id>

# Cache stats (write pending % — warn at 31%, critical at 50%)
symstat -sid <sid> list -type cache

# Back-end and SRDF stats
symstat -sid <sid> list -type be
symstat -sid <sid> list -type rdf

# Collect 15-minute snapshot for Dell TAC
symstat -sid <sid> list -type sg -i 60 -c 15 > /tmp/sg-perf-$(date +%Y%m%d).txt &
symstat -sid <sid> list -type dev -i 60 -c 15 > /tmp/dev-perf-$(date +%Y%m%d).txt &
symstat -sid <sid> list -type cache -i 60 -c 15 > /tmp/cache-perf-$(date +%Y%m%d).txt &
wait
```


```text title="Expected output"
Symmetrix ID: 000123456789012

Storage Group Stats:
SG_Name                          Num_Devs  MB/sec  IOs/sec  Util%  Resp_ms
PROD_DB_01                            128   1245.3   18932    87.2     4.2
PROD_APP_02                            64    892.1   14521    72.1     3.8
DEV_TEST_03                            32    145.2    2341    18.5     1.9
BACKUP_POOL                           256    523.8    8765    45.3     2.1
...

Device Stats (Top 20 by IOPS):
Dev_Name  Num_Tracks  MB/sec  IOs/sec  Util%  Resp_ms
00ABC     1048576     156.2    4521    92.1     5.3
00DEF     1048576     142.8    4187    88.7     4.9
00GHI     1048576     138.5    4012    85.2     4.6
...

Director Stats:
Dir_ID  MB/sec  IOs/sec  Util%  Resp_ms  Queue_Depth
FA-1D    2341.5   32145    91.2     4.8        12
FA-2D    2156.3   29876    88.5     4.5        10
SE-1D     892.1   14521    72.1     3.8         6

Port Stats (FA-1D:0):
Port  MB/sec  IOs/sec  Util%  Resp_ms  Initiators
0     1245.3   18932    87.2     4.2        24
1     1096.2   13213    80.1     3.9        18

Cache Stats:
Write_Pending%  Read_Hit%  Write_Hit%  MB_Cached
28.4            94.2       87.1        12845

Back-end Stats:
BE_Dir  MB/sec  IOs/sec  Util%  Resp_ms
BE-1D   1523.4   21456    78.9     3.4
BE-2D   1401.2   19832    75.2     3.1

SRDF Stats:
RDF_Pair  State  MB/sec  Lag_ms  Consistency_Grp
R1_PROD   Synced  245.3   12.4    CG_PROD_01
R2_DR     Synced  198.7    8.9    CG_PROD_02

[1] 24531
[2] 25642
[3] 26753
---OUTPUT---
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symstat: Error: Invalid SID <sid>` | Replace `<sid>` with the actual Symmetrix ID (e.g., `000123456789012`) or use `symcfg list` to discover valid SIDs. |
    | `symstat: Error: Storage group <sg_name> not found` | Verify the storage group name exists with `symsg list -sid <sid>` before querying. |
    | `symstat: Error: Insufficient privileges` | Run the command with appropriate sudo privileges or as a user with Symmetrix administrator role. |
## Events & Audit

```bash
# System events
symevent list -sid <sid>
symevent list -sid <sid> -v
symevent list -sid <sid> -start_time "01/01/2026 00:00:00"
symevent list -sid <sid> -start_time "01/01/2026 00:00:00" -end_time "01/02/2026 00:00:00"
symevent list -sid <sid> -v | grep -i "WARNING\|ERROR\|FATAL"
symevent list -sid <sid> -v | grep -i "uncleared\|active"
symevent list -sid <sid> -v | grep -i "disk\|drive\|BE\|DAE"
symevent list -sid <sid> -v | grep -i "RDF\|SRDF\|replication"
symevent list -sid <sid> -v | grep -i "port\|director\|link"

# Audit log
symaudit list -sid <sid>
symaudit list -sid <sid> -v
symaudit list -sid <sid> -start_time "01/01/2026 00:00:00"
symaudit list -sid <sid> -user <username>
symaudit list -sid <sid> -v | grep -i "Create\|Delete\|Modify\|SRDF"

# Export for support case
symevent list -sid <sid> -v -output csv > /tmp/events-$(date +%Y%m%d).csv
symaudit list -sid <sid> -v > /tmp/audit-$(date +%Y%m%d).txt
```


```text title="Expected output"
# System events
Event ID    Timestamp            Severity  Message
12847       01/15/2026 14:23:45  INFO      Cache flush completed successfully
12848       01/15/2026 14:25:12  WARNING   Director 4e temperature elevated to 68°C
12849       01/15/2026 14:27:33  INFO      SRDF link synchronized
12850       01/15/2026 14:30:01  ERROR     Backend drive 015,0,2 predictive failure detected

Event ID    Timestamp            Severity  Director  Message
12847       01/15/2026 14:23:45  INFO      SE-1      Cache flush completed successfully
12848       01/15/2026 14:25:12  WARNING   4e        Director 4e temperature elevated to 68°C
12849       01/15/2026 14:27:33  INFO      SE-2      SRDF link synchronized
12850       01/15/2026 14:30:01  ERROR     BE-1      Backend drive 015,0,2 predictive failure detected

12847       01/15/2026 14:23:45  INFO      Cache flush completed successfully
12848       01/15/2026 14:25:12  WARNING   Director 4e temperature elevated to 68°C

12850       01/15/2026 14:30:01  ERROR     Backend drive 015,0,2 predictive failure detected
12851       01/15/2026 14:35:22  WARNING   DAE 015 fan module 2 operating at reduced speed

12847       01/15/2026 14:23:45  WARNING   Director 4e temperature elevated to 68°C
12850       01/15/2026 14:30:01  ERROR     Backend drive 015,0,2 predictive failure detected

12849       01/15/2026 14:27:33  INFO      SRDF link synchronized
12852       01/15/2026 15:01:10  WARNING   RDF link latency 45ms (threshold: 50ms)

12848       01/15/2026 14:25:12  WARNING   Director 4e temperature elevated to 68°C
12853       01/15/2026 15:15:44  ERROR     Port 4e:0 link down detected

# Audit log
Timestamp            User         Action      Object                  Status
01/15/2026 09:30:22  admin        Create      LUN 0x0001234567890ABC  Success
01/15/2026 10:15:44  operator     Modify      Storage Group SG_PROD   Success
01/15/2026 11:22:33  admin        Delete      Snapshot SNAP_20260115  Success
01/15/2026 13:45:10  backup_svc   Create      SRDF pair PAIR_RDF_01   Success

Timestamp            User         Action      Object                  Status
01/15/2026 09:30:22  admin        Create      LUN 0x0001234567890ABC  Success
01/15/2026 10:15:44  operator     Modify      Storage Group SG_PROD   Success
01/15/2026 11:22:33  admin        Delete      Snapshot SNAP_20260115  Success
01
```
## Device Groups (Legacy)

Device groups are the legacy SYMCLI grouping mechanism (pre-Unisphere for PowerMax). For current deployments, use storage groups via `symsg`. Device groups remain relevant for SRDF scripts and older Solutions Enabler workflows.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Powermax — Procedures](../procedures/)
- [Powermax — Scripts](../scripts/)
- [Powermax — Health Checks](../health-checks/)
