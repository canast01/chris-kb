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

---

## See also

- [Ceph — Common Issues](../../troubleshooting/common-issues/)
- [Ceph — Procedures](../procedures/)
- [Ceph — CLI Reference](../cli-reference/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
