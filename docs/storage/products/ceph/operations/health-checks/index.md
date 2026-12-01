---
tags:
  - ceph
  - operations
description: "Ceph health check routine: cluster status, OSD up/in counts, PG state verification, MON quorum, capacity thresholds, and recovery progress monitoring."
---
# Ceph — Health Checks

<div class="kb-summary">
Ceph health check routine: cluster status, OSD up/in counts, PG state verification, MON quorum, capacity thresholds, and recovery progress monitoring.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
run_this_routine: "Run This Routine" {shape: rectangle}
comprehensive_manual_checks: "Comprehensive Manual Checks" {shape: rectangle}
healthwarn_triage: "HEALTH_WARN Triage" {shape: rectangle}
osdspecific_checks: "OSD-Specific Checks" {shape: rectangle}
recovery_monitoring: "Recovery Monitoring" {shape: rectangle}
capacity_thresholds: "Capacity Thresholds" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> run_this_routine
run_this_routine -> comprehensive_manual_checks
comprehensive_manual_checks -> healthwarn_triage
healthwarn_triage -> osdspecific_checks
osdspecific_checks -> recovery_monitoring
recovery_monitoring -> capacity_thresholds
capacity_thresholds -> generate_report
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run `ceph-health-check.sh` from the [Scripts](../scripts/#ceph-health-checksh) page. Alert on exit codes 2 (problem or muted alert) and 3 (UNKNOWN). **The old check always passed its monitor check**, even if it couldn't reach the cluster.

## Comprehensive Manual Checks

```bash
# 1. Overall cluster health — always start here
ceph -s
ceph health detail

# 2. OSD status — all should be up and in
ceph osd stat
ceph osd tree | grep -E "down|out"
# Any "down" or "out" entry requires immediate investigation

# 3. PG summary — look for non active+clean states
ceph pg stat
ceph pg dump_stuck | head -20    # show stuck PGs (inactive/unclean/undersized)
ceph pg dump_stuck inactive      # detail on PGs that cannot service I/O
ceph pg dump_stuck unclean       # PGs with incorrect replica count

# 4. MON quorum — all MONs must be in quorum
ceph mon stat
ceph quorum_status --format json | python3 -m json.tool | \
  grep -E "quorum_leader_name|quorum\b"

# 5. Capacity — check per-pool and per-OSD utilisation
ceph df
ceph df detail                              # per-pool usage with quota info
ceph osd df tree | sort -k8 -rn | head -10 # top OSDs by usage %

# 6. Recovery progress (if any)
ceph -s | grep -i recover
watch -n5 "ceph -s | grep -E 'health|pgs|recover'"

# 7. Recent errors in cluster log
ceph log last 20 | grep -iE "error|warn|failed"
```


```text title="Expected output"
cluster:
    id:     a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d
    health: HEALTH_OK
    
mon: 3 mons at {mon01=10.0.1.10:6789/0,mon02=10.0.1.11:6789/0,mon03=10.0.1.12:6789/0}
        election epoch 156, quorum 0,1,2 [mon01,mon02,mon03], out of quorum: none
    mgr: mgr01(active, since 8d), standbys: mgr02, mgr03
    mds: cephfs:1 {0=mds01=up:active} 2 up:standby
    osd: 12 osds: 12 up (since 3d), 12 in (since 3d); flags sortbitwise,require_jewel_osds,require_kraken_osds

  pools:   4 pools, 256 pgs
  objects: 2.34M objects, 4.56 TiB
  usage:   6.78 TiB used, 18.22 TiB / 25 TiB avail
  pgs:     256 active+clean

 +++ HEALTH DETAIL +++
HEALTH_OK

 +++ OSD STAT +++
12 osds: 12 up, 12 in

 +++ PG STAT +++
256 pgs: 256 active+clean; 0 B data, 6.78 TiB used, 18.22 TiB / 25 TiB avail

 +++ MON STAT +++
e3: 3 mons at {mon01=10.0.1.10:6789/0,mon02=10.0.1.11:6789/0,mon03=10.0.1.12:6789/0}, election epoch 156, quorum 0,1,2 [mon01,mon02,mon03], out of quorum: none

 +++ CAPACITY (ceph df) +++
CLASS     SIZE       AVAIL      USED       RAW USED   %RAW USED
all       25 TiB     18.22 TiB  6.78 TiB   6.78 TiB       27.12
ssd       25 TiB     18.22 TiB  6.78 TiB   6.78 TiB       27.12

--- Per-Pool Usage ---
POOL                 ID     USED      %USED     MAX AVAIL     OBJECTS
rbd-pool             1      2.34 TiB   9.36     18.22 TiB     1.2M
cephfs_data          2      1.89 TiB   7.56     18.22 TiB     890K
cephfs_metadata      3      45 GiB    0.18     18.22 TiB     234K
rgw.buckets.data     4      2.10 TiB   8.40     18.22 TiB     567K

--- Top 10 OSDs by Usage ---
ID  CLASS
```
## HEALTH_WARN Triage

| Warning Code | Cause | Remediation |
|---|---|---|
| `OSD_NEARFULL` | OSD disk > 85% used | Add OSDs; or `ceph osd reweight-by-utilization` |
| `OSD_FULL` | OSD disk > 95% used | Stop writes, add OSDs immediately |
| `CLOCK_SKEW_DETECTED` | NTP drift > 0.05 s between hosts | `chronyc makestep` on offending host; verify with `ceph time-sync-status` |
| `TOO_FEW_PGS` / `TOO_MANY_PGS` | Pool PG count not optimised | `ceph osd pool set <pool> pg_autoscale_mode on` |
| `LARGE_OMAP_OBJECTS` | RGW/RBD index objects oversized | Run `radosgw-admin bucket check` and compact with `radosgw-admin gc process` |
| `MON_DISK_LOW` | MON host disk < 30% free | Expand disk or clean old logs under `/var/lib/ceph/mon/` |
| `POOL_NO_REDUNDANCY` | Pool replicated with size=1 | `ceph osd pool set <pool> size 3` |
| `SLOW_OPS` | OSD or MON slow request latency | Check OSD disk health; see OSD-specific checks below |
| `PG_NOT_SCRUBBED` | PG has not been scrubbed in >2 weeks | Find out why: check for `noscrub` flags, OSD health and load |
| `AUTH_INSECURE_GLOBAL_ID_RECLAIM` | Clients using old auth protocol | Upgrade clients; then `ceph config set mon auth_allow_insecure_global_id_reclaim false` |

## OSD-Specific Checks

```bash
# Check slow ops — OSD latency issues
# Sort by commit latency (column 3); highest values = slowest OSDs
ceph osd perf | sort -k3 -rn | head -10

# Dump in-flight ops on a specific OSD (useful when SLOW_OPS warning is active)
ceph daemon osd.<id> dump_ops_in_flight
# Look for ops with age > 30 s; indicates slow disk or network

# Check OSD configuration at runtime
ceph daemon osd.<id> config show | grep -E "osd_op_timeout|osd_disk_threads"

# Check OSD disk device health (if smartmontools installed)
ceph device get-health-metrics <device-id>
ceph device ls    # list device IDs known to the cluster

# To replace an OSD, follow the steps on the Procedures page. Don't force it.
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/health-checks/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error ENOENT: osd.<id> does not exist` | Verify the OSD ID exists with `ceph osd tree` before running daemon commands. |
    | `Error: unable to get device health metrics: (22) Invalid argument` | Ensure smartmontools is installed on the OSD host and the device ID matches output from `ceph device ls`. |
    | `Error EBUSY: osd.<id> is still in use` | **Don't force it.** Find out why Ceph still needs the OSD. See [Procedures](../procedures/). |
## Recovery Monitoring

```bash
# Live recovery progress — updates every 5 s
watch -n5 "ceph -s | grep -E 'health|pgs|recover|backfill'"

# Detailed stuck PG information
ceph pg dump_stuck degraded
ceph pg dump_stuck unclean
ceph pg dump_stuck inactive

# Don't set nobackfill to speed up recovery: it PAUSES backfill.

# Throttle recovery if impacting client I/O
ceph tell osd.* injectargs '--osd-max-backfills 1'
ceph tell osd.* injectargs '--osd-recovery-max-active 1'

# Watch bytes remaining
watch -n10 "ceph -s | grep -E 'misplaced|degraded|recovering'"
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/health-checks/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error ENOENT: pg dump_stuck: unknown command` | Verify Ceph version supports `pg dump_stuck` (added in Luminous); use `ceph pg stat` as fallback on older versions. |
    | `Error: HEALTH_ERR: 1 pg stuck degraded; recovery blocked` | Check for full OSDs with `ceph df` and delete non-essential data, or add capacity before recovery can proceed. |
    | `Error: osd.X: injectargs: unknown option 'osd-max-backfills'` | Confirm the OSD daemon version matches your Ceph cluster version, as option names vary between releases. |
## Capacity Thresholds

| Threshold | Default % | Flag Name | Effect |
|---|---|---|---|
| Nearfull | 85% | `osd_nearfull_ratio` | `HEALTH_WARN OSD_NEARFULL`; writes continue |
| Backfillfull | 90% | `osd_backfillfull_ratio` | New backfill operations blocked to this OSD |
| Full | 95% | `osd_full_ratio` | `HEALTH_ERR OSD_FULL`; writes to this OSD stopped |

```bash
# Check current threshold settings
ceph osd dump | grep -E "nearfull|full_ratio|backfillfull"

# Don't lower the full ratio just to get earlier warnings. Writes stop when an OSD
# goes over it, so this could stop writes straight away.

# View per-OSD utilisation sorted by % used
ceph osd df | sort -k7 -rn | head -20
# Column 7 = % used; top entries are the fullest OSDs
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/health-checks/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EACCES: insufficient capabilities to set osd options` | Run the command with appropriate admin privileges or ensure your keyring has `osd` capability. |
    | `Error: invalid value '0.80': must be between 0.0 and 1.0` | Use decimal ratios between 0 and 1 (e.g., 0.80 for 80%), not percentages. |
## Manual Spot Checks

```bash
# Cluster I/O rates — real-time read/write throughput
ceph -s | grep "client:"

# Slow OSD requests (> 30 s default threshold)
ceph health detail | grep -i slow

# Clock skew check
ceph time-sync-status

# Scrub progress (background data integrity check)
ceph pg dump | grep -c scrubbing
ceph osd scrub osd.5    # trigger scrub on specific OSD
ceph osd deep-scrub osd.5   # trigger deep scrub (checksums)

# Backfill/recovery progress
ceph -s | grep -E "degraded|recovering|backfilling"
ceph pg dump_stuck degraded   # show degraded PG details
```


```text title="Expected output"
client: 512 MiB/s rd, 256 MiB/s wr, 1.2k op/s
HEALTH_WARN Slow OSD requests 12
  OSD_SLOW_PING_TIME_FRONT Host osd.3 is slow to respond on front network
  OSD_SLOW_PING_TIME_BACK Host osd.7 is slow to respond on back network
osd.0: SYNCHRONIZED, age 47s, last updated 2024-01-15T09:23:15.847392+00:00
osd.1: SYNCHRONIZED, age 48s, last updated 2024-01-15T09:23:14.921847+00:00
osd.2: SYNCHRONIZED, age 46s, last updated 2024-01-15T09:23:16.102561+00:00
12
instructing osd.5 to scrub
instructing osd.5 to deep-scrub
degraded+peering, 24 pg degraded, 18 pg recovering
PG_STAT OBJECTS MISSING_ON_PRIMARY DEGRADED MISPLACED UNDERSIZE PEERING STATE
1.a4        512         0           8         0         0 [3,7,2]p8 degraded+peering
1.b2        768         2          16         4         0 [5,1,4]p5 degraded+peering
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error ENOENT: error calling ceph_mon_command` | Ensure the Ceph cluster is running and the admin keyring is properly configured in `/etc/ceph/ceph.client.admin.keyring`. |
    | `HEALTH_ERR: [WRN] SLOW_OSD_REQUESTS` | Investigate slow OSDs with `ceph osd perf` and check network latency, disk I/O, or CPU contention on affected nodes. |
---

## See also

- [Ceph — Common Issues](../../troubleshooting/common-issues/)
- [Ceph — Procedures](../procedures/)
- [Ceph — CLI Reference](../cli-reference/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
