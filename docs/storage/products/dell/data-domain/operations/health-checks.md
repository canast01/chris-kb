---
tags:
  - dell
  - operations
description: "Health Checks reference covering Daily Checks, Weekly Health Check, Health Check — Pre-Change, Capacity Monitoring, Replication Health and 3 more sections."
---
# Data Domain — Health Checks

<div class="kb-summary">
Health Checks reference covering Daily Checks, Weekly Health Check, Health Check — Pre-Change, Capacity Monitoring, Replication Health and 3 more sections.

*Applies to: Data Domain DD OS 7.x*
</div>

```vegalite
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "title": {
    "text": "Health Checks \u2014 Thresholds",
    "fontSize": 13,
    "fontWeight": "normal"
  },
  "width": 480,
  "height": {
    "step": 26
  },
  "data": {
    "values": [
      {
        "metric": "Post-comp used",
        "zone": "Safe",
        "val": 80
      },
      {
        "metric": "Post-comp used",
        "zone": "Alert",
        "val": 20
      },
      {
        "metric": "MTree quota used",
        "zone": "Safe",
        "val": 85
      },
      {
        "metric": "MTree quota used",
        "zone": "Alert",
        "val": 15
      }
    ]
  },
  "mark": {
    "type": "bar",
    "cornerRadiusEnd": 3
  },
  "encoding": {
    "y": {
      "field": "metric",
      "type": "nominal",
      "axis": {
        "title": null,
        "labelLimit": 200
      },
      "sort": null
    },
    "x": {
      "field": "val",
      "type": "quantitative",
      "stack": "normalize",
      "axis": {
        "title": "Threshold boundary",
        "format": ".0%"
      }
    },
    "color": {
      "field": "zone",
      "type": "nominal",
      "scale": {
        "domain": [
          "Safe",
          "Alert"
        ],
        "range": [
          "#15803d",
          "#dc2626"
        ]
      },
      "legend": {
        "title": "Zone"
      }
    },
    "order": {
      "field": "zone",
      "sort": [
        "Safe",
        "Alert"
      ]
    },
    "tooltip": [
      {
        "field": "metric",
        "type": "nominal",
        "title": "Metric"
      },
      {
        "field": "zone",
        "type": "nominal",
        "title": "Zone"
      },
      {
        "field": "val",
        "type": "quantitative",
        "title": "Segment %",
        "format": ".0f"
      }
    ]
  }
}
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Daily Checks

![Daily Checks](../../../../../assets/storage-dell-data-domain-hc-daily-checks.svg)

```d2
direction: down

start: "Check alerts, disks, space,\nreplication and backup connections" {shape: rectangle}
problem: "Are there any errors, or is space low?" {shape: diamond}
record: "Record the results" {shape: rectangle}
keep: "Record the problem\nDon't delete anything, change replication\nor start cleaning" {shape: rectangle}
cause: "Find the cause with the backup team" {shape: rectangle}
safe: "Is it fully understood, with an approved fix?" {shape: diamond}
help: "Contact Dell support\nIf space is low, say it's urgent" {shape: rectangle}
fix: "Follow the approved fix, then check again" {shape: rectangle}

start -> problem
problem -> record: "No"
problem -> keep: "Yes or not sure"
keep -> cause -> safe
safe -> help: "No or not sure"
help -> safe: "Check again with their help"
safe -> fix: "Yes"
fix -> start
```

*This is a general safety rule, not a Dell procedure.*

## Run This Routine

1. **System status:** `sysstat` — overall health and uptime
2. **Filesystem status:** `filesys status` — check "File system is enabled and running"
3. **Dedup ratio:** `filesys show compression` — verify compression ratio in expected range
4. **Disk health:** `disk show state` — all disks in Normal state
5. **Replication status (if configured):** `replication status` — check all contexts Replicating or Idle
6. **Cleaner status:** `filesys clean show` — check last clean timestamp
7. **Space usage:** `filesys show space` — flag if >80% used

## Health Check — Pre-Change

![Health Check — Pre-Change](../../../../../assets/storage-dell-data-domain-hc-health-check-pre-change.svg)

Run these checks before any planned change or as first-response steps when investigating backup failures or capacity alerts.

- [ ] `filesys status` — filesystem is `Enabled` and `Running`
- [ ] `filesys show space` — post-compression usage below 80%; at least 10–15% raw capacity free for cleaner operation
- [ ] `filesys show compression` — global dedup ratio above 10:1; note if it has dropped since the last check
- [ ] `alerts show current` — no active hardware alerts (disk, fan, PSU, NIC)
- [ ] `replication show` — all contexts in `Normal` or `Replicating` with no lag growing unboundedly
- [ ] `ddboost status` — DDBoost service is active and all storage units are accessible
- [ ] `system show` — system hardware health is clean; note firmware version
- [ ] `mtree list` — all MTrees are accessible; per-MTree quotas are not exhausted

```bash
# Check filesystem operational status
filesys status

# Show pre- and post-compression space usage
filesys show space

# Show global deduplication and compression ratio
filesys show compression

# Show all replication contexts, their state, and lag
replication show

# Show per-context replication throughput and detailed status
replication status

# List all MTrees and their individual space usage
mtree list

# Show per-MTree dedup ratio for a specific MTree
mtree show compression mtree /data/col1/<mtree-name>

# List DDBoost-connected clients and storage unit status
ddboost show clients

# Show DDBoost service status
ddboost status

# Show all currently active system alerts
alerts show current

# Show system hardware health and DDOS version
system show
```

## Capacity Monitoring

![Capacity Monitoring](../../../../../assets/storage-dell-data-domain-hc-capacity-monitoring.svg)

| Metric | Threshold | Action |
|---|---|---|
| Post-comp used | > 80% | Find out what changed, plan more space and use [the cleaning checks](procedures.md#running-cleaning) |
| MTree quota used | > 85% | Find out what changed and check free space with the backup team. Don't expire data just to free space |
| Cleaning last run | > 7 days | Find out why, then use [the cleaning checks](procedures.md#running-cleaning) |
| Replication lag | > 4 hours | Investigate network or source load |

## Replication Health

![Replication Health](../../../../../assets/storage-dell-data-domain-hc-replication-health.svg)

```bash
# All replication contexts
replication show all

# Contexts not in replicating or idle state
replication status | grep -v "replicating\|idle"

# Lag detail per context
replication show stats
```

## Hardware Health

![Hardware Health](../../../../../assets/storage-dell-data-domain-hc-hardware-health.svg)

```bash
# Disk states (no failed or reconstructing disks)
disk show state | grep -v normal

# Enclosure health (power, fans, temperature)
enclosure show hardware | grep -iE "fault|failed|warning"

# RAID group status
raid show all | grep -v "normal\|OK"
```

## Pre-Change Checklist

- [ ] No critical or error alerts active
- [ ] Filesystem enabled and healthy
- [ ] All disks in normal state
- [ ] No RAID rebuild in progress
- [ ] Replication lag within acceptable range
- [ ] Cleaning not in progress (or aware it may run)
- [ ] Support bundle taken for baseline

## Health Summary Table

| Check | Expected | Command |
|---|---|---|
| Active alerts | None critical | `alert show current` |
| Filesystem state | Enabled | `filesys status` |
| Disk state | All normal | `disk show state` |
| RAID state | Normal | `raid show all` |
| Replication lag | < 4 hours | `replication show stats` |
| Capacity used | < 80% | `filesys show space` |
| Last cleaning | < 7 days | `filesys clean status` |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — CLI Reference](../cli-reference/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
