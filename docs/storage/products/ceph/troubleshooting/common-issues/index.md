---
tags:
  - ceph
  - troubleshooting
search:
  boost: 1.5
description: "Troubleshooting guide for frequent Ceph problems: OSD down/out, PG degraded and stuck, slow requests, nearfull/full cluster, clock skew, MON quorum loss..."
---
# Ceph — Common Issues

<div class="kb-summary">
Troubleshooting guide for frequent Ceph problems: OSD down/out, PG degraded and stuck, slow requests, nearfull/full cluster, clock skew, MON quorum loss, and recovery that won't complete.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

C: "Check OSD log\nsmartctl + journalctl" {shape: rectangle}
D: "Restart OSD or\nreplace disk" {shape: rectangle}
F: "ceph pg dump_stuck\nFind affected OSDs" {shape: rectangle}
G: "Bring OSD back up\nor replace" {shape: rectangle}
A: "Start: ceph -s shows unhealthy" {shape: rectangle}
I: "Stop heavy writes\nthen add OSDs" {shape: rectangle}
K: "SSH to MON hosts\nrestart failed MONs" {shape: rectangle}
M: "ceph osd perf\niostat on OSD host" {shape: rectangle}
N: "Escalate to diagnostics/" {shape: rectangle}

C -> D
F -> G
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
osd_down: "OSD Down" {shape: rectangle}
healtherr_osd_full: "HEALTH_ERR: OSD Full" {shape: rectangle}
slow_ops_high_latency: "Slow Ops / High Latency" {shape: rectangle}
pg_degraded_undersized_stuck: "PG Degraded / Undersized / Stuck" {shape: rectangle}
clock_skew: "Clock Skew" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> osd_down: investigate
symptom -> healtherr_osd_full: investigate
symptom -> slow_ops_high_latency: investigate
symptom -> pg_degraded_undersized_stuck: investigate
symptom -> clock_skew: investigate
diagnostic_flow -> resolution
osd_down -> resolution
healtherr_osd_full -> resolution
slow_ops_high_latency -> resolution
pg_degraded_undersized_stuck -> resolution
clock_skew -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## OSD Down

```bash
# Identify down OSDs
ceph health detail | grep OSD_DOWN
ceph osd tree | grep down

# Check OSD log (most common cause: disk error, kernel issue, or OOM kill)
journalctl -u ceph-osd@5 -n 100 --no-pager
# Or via cephadm:
ceph orch daemon logs osd.5 | tail -100

# Check disk health
smartctl -a /dev/sdb | grep -E "Reallocated|Pending|Offline|Error"

# If disk is healthy but OSD crashed: restart OSD
ceph orch daemon restart osd.5

# If disk has errors: replace the OSD (see Procedures page)

# Check if OSD is timing out due to network
ceph osd perf | grep osd.5   # check commit/apply latency

# Check for OOM kill
dmesg | grep -i oom | tail -20
# If OOM: increase osd_memory_target
ceph config set osd osd_memory_target 6G  # adjust per available RAM
```

## HEALTH_ERR: OSD Full

When the cluster hits the `full ratio` (default 95%), all writes are blocked including replication and recovery.

!!! danger "Don't fill the last bit of free space"
    Ceph stops writes to **protect your data**. Don't go around that limit, and don't
    change `min_size` to free space. That doesn't free any, and it can put data at risk.

```bash
ceph health detail
ceph df
ceph osd df
ceph osd dump | grep full_ratio
```

```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/health-checks/
```

1. Stop or slow down the workloads that are writing data. Find out if one OSD is much fuller than the others, or if an OSD has failed.
2. **Add space by adding OSDs.** This is what Ceph recommends. See [No Free Drive Space](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-osd/).
3. Ceph says you can raise the full ratio by **a small amount** as a **short-term** fix. Get expert help first, write down the current value, and put it back when you've added space.
4. Don't delete images, pools or snapshots unless their owner agrees and you have a tested backup.

## Slow Ops / High Latency

```bash
# Symptoms: HEALTH_WARN "X requests are blocked"
ceph health detail | grep SLOW_OPS
ceph osd perf | sort -k3 -rn | head -10  # sort by commit_latency; high value = disk issue

# Check disk I/O on OSD host (await > 50 ms = disk saturated)
iostat -dx 5 3 | grep -E "^sd|Device"

# Test cluster network bandwidth (expect ≥ 10 Gbps on 10 GbE)
iperf3 -c ceph-node2 -t 10 -P 4

# Check BlueStore WAL/DB usage
ceph daemon osd.5 perf dump | grep -E "wal|db|commit"

# Temporarily disable scrubbing if it is contributing to latency
ceph osd set noscrub
ceph osd set nodeep-scrub
# Re-enable after resolving: ceph osd unset noscrub

# Limit recovery I/O to reduce impact on client ops
ceph config set osd osd_max_backfills 1
ceph config set osd osd_recovery_max_active_hdd 2

# Check slow op details (shows which object and which client)
ceph daemon osd.5 dump_ops_in_flight
ceph daemon osd.5 dump_historic_ops
```

## PG Degraded / Undersized / Stuck

```bash
# Check PG status
ceph pg stat
ceph pg dump_stuck                    # all stuck PGs
ceph pg dump_stuck unclean | head -20  # identify PGs and their OSDs

# PG states requiring action:
# active+degraded   = Some replicas missing; cluster recovering; usually self-resolves
# inactive          = No primary OSD; I/O blocked; urgent — check which OSD is down
# stale             = Primary OSD hasn't reported in; check MON-OSD connectivity
# incomplete        = Not enough OSDs to form a quorum for the PG; data at risk
# active+undersized = Replica count below min_size (one or more OSDs down)

# Find which OSDs are mapped to a specific PG
ceph pg map 1.5a    # shows: osd.[primary] [osd.secondary, ...]

# Don't start with "ceph pg repair". Find out what's wrong first (see Procedures).

# Identify which OSDs are down causing undersized PGs
ceph osd tree | grep -E "down|out"

# If an OSD is lost and any PG is inactive or incomplete, STOP and get help. Keep the disk.

# Don't lower min_size to get writes working again: it can cause data loss.
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-pg/
```

## Clock Skew

```bash
# MONs require clock sync within 0.05 s (50 ms); > 1 s can cause MON election failures
ceph health detail | grep CLOCK_SKEW

# Show per-MON skew values
ceph time-sync-status

# Check NTP on affected nodes
chronyc tracking
chronyc sources -v

# Fix: restart chrony if drifted
systemctl status chronyd
systemctl restart chronyd

# Check clock difference between MON nodes
for host in $(ceph mon dump | awk '/^[0-9]/{print $3}' | cut -d: -f1); do
  echo -n "$host: "; ssh $host date -u +%T
done

# Verify MON clock skew after fix
ceph health detail | grep -E "CLOCK|TIME"
```

## MON Quorum Lost

A MON quorum loss blocks all writes and most reads. Minimum 2 of 3 MONs (or 3 of 5) must be up.

!!! danger "Keep every monitor's data"
    If most monitors are down, normal `ceph` commands won't work. **Don't delete or rebuild
    a monitor.** Back up each monitor's data first, and get expert help if you can.

1. Check the power, network, disk space and clocks on **every** monitor host.
2. Check each monitor's status and logs on its own host. With cephadm, run `cephadm ls` to find its service name, then `cephadm logs --name mon.<id>`.
3. Try to bring the existing monitors back first. **Most of them must be running** for the cluster to work.
4. If you can't, follow [Removing Monitors from an Unhealthy Cluster](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-mons/). You must stop **all** monitors, then edit a copy of the monitor map taken from a surviving one. Those commands are for package installs, so ask for help if you use cephadm.
5. If every monitor's data is lost, see [Troubleshooting Monitors](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/). **Stop and get expert help.**

---

## See also

- [Ceph — Diagnostics](../diagnostics/)
- [Ceph — Escalation](../escalation/)
- [Ceph — Health Checks](../../operations/health-checks/)

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable
