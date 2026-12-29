---
tags:
  - netapp
  - operations
description: "Health Checks reference covering Health Check Decision Flow, Daily Checks, Health Check, Cluster Health, Pre-Change Checklist and 1 more sections."
---
# ONTAP — Health Checks

<div class="kb-summary">
Health Checks reference covering Health Check Decision Flow, Daily Checks, Health Check, Cluster Health, Pre-Change Checklist and 1 more sections.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

1. **Cluster health** — `cluster show -health true` — all nodes should return Healthy
2. **Node status** — `system node show` — all nodes should be Online
3. **Volume health** — `volume show -state !online` — should return no entries
4. **Aggregate status** — `storage aggregate show -state !online` — should return no entries
5. **Disk health** — `storage disk show -broken` — should return no entries
6. **SVM status** — `vserver show -operational-state !running` — all SVMs should be Running
7. **SnapMirror health** — `snapmirror show -healthy false` — should return empty
8. **NVRAM battery** — `system node environment sensors show -type battery-life` — no sensor outside its normal range

## Health Check Decision Flow

![Health Check Decision Flow](../../../../../assets/storage-netapp-ontap-hc-health-check-decision-flow.svg)

```d2
direction: down

a: "cluster show\nstorage failover show" {shape: rectangle}
b: "storage disk show -broken" {shape: rectangle}
c: "storage aggregate show" {shape: rectangle}
e: "snapmirror show" {shape: rectangle}
f: "system health alert show" {shape: rectangle}
q: "Any problem\nin any check?" {shape: diamond}
z: "Record the result" {shape: rectangle}
x: "Handle the most serious first\nnode, then disk, space, replication" {shape: rectangle}

a -> b
b -> c
c -> e
e -> f
f -> q: "run them all"
q -> z: "No"
q -> x: "Yes"
```

## Daily Checks

![Daily Checks](../../../../../assets/storage-netapp-ontap-hc-daily-checks.svg)

| Check | Command | Notes |
|---|---|---|
| [ ] Run `cluster show` | `cluster show` | verify all nodes are healthy and HA pairs are configured |
| [ ] Run `storage disk show -broken` | `storage disk show -broken` | confirm zero broken or failed disks |
| [ ] Run `storage aggregate show -fields percent-used` | `storage aggregate show -fields percent-used` | flag any aggregate above 85% used |
| [ ] Run `snapmirror show -fields lag-time,healthy` | `snapmirror show -fields lag-time,healthy` | confirm all relationships healthy and lag within RPO |
| [ ] Run `system health alert show` | `system health alert show` | review and action any active health alerts |
| [ ] Run `storage failover show` | `storage failover show` | confirm HA takeover state is normal on all nodes |
| [ ] Run `volume show -fields volume,state,percent-used` | `volume show -fields volume,state,percent-used` | confirm all volumes are online and below threshold |
| [ ] Run `event log show -message-name callhome.*` | `event log show -message-name callhome.*` | check for any callhome EMS events since last check |

## Health Check

![Health Check](../../../../../assets/storage-netapp-ontap-hc-health-check.svg)

- [ ] Cluster node count and status match expected inventory
- [ ] Every node shows `true` for takeover possible: `storage failover show`
- [ ] No aggregates above 85% used (warning) or 90% (critical)
- [ ] All SnapMirror relationships show `healthy: true`
- [ ] No active health alerts with severity `error` or higher
- [ ] All SVMs are running: `svm show -state running`
- [ ] Network interfaces all online: `network interface show -status-oper down` returns no results
- [ ] AutoSupport last sent within expected interval: `system node autosupport history show`

```bash
# Cluster node and HA status
cluster show
storage failover show

# Aggregate capacity — flag anything above 85%
storage aggregate show -fields aggregate,percent-used,state

# Volume space usage across all SVMs
volume show -fields volume,state,percent-used

# SnapMirror relationship health and lag time
snapmirror show -fields source-path,destination-path,lag-time,healthy,state

# Broken or failed disks
storage disk show -broken

# Active health alerts
system health alert show

# Recent callhome EMS events
event log show -message-name callhome.*

# SVM and LIF status
svm show
network interface show -status-oper down
```

## Cluster Health

![Cluster Health](../../../../../assets/storage-netapp-ontap-hc-cluster-health.svg)

```bash
cluster show
# All nodes should show health: true and eligibility: true

system health status show
# Overall status should be: ok
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Node prod-node-02 health: false` | Check node logs with `system node run -node prod-node-02 -command syslog tail` and resolve hardware or software faults before proceeding. |

### Node Health

![Node Health](../../../../../assets/storage-netapp-ontap-hc-node-health.svg)

```bash
system node show
# All nodes should be: up

system node show -fields uptime,health
```

### HA Pair Status

![HA Pair Status](../../../../../assets/storage-netapp-ontap-hc-ha-pair-status.svg)

```bash
storage failover show
# Both nodes should show: Connected, Not in takeover
```

| State | Meaning |
|---|---|
| Connected, Not in takeover | Healthy — HA active |
| Connected, Waiting for giveback | Node in takeover; manual giveback may be needed |
| Disconnected | HA link down; investigate immediately |

### Disk Health

![Disk Health](../../../../../assets/storage-netapp-ontap-hc-disk-health.svg)

```bash
storage disk show -broken
# Any output here requires investigation

storage disk show -container-type spare
# Confirm spare disks are available for RAID rebuild
```

### Aggregate Health

![Aggregate Health](../../../../../assets/storage-netapp-ontap-hc-aggregate-health.svg)

```bash
storage aggregate show -state !online
# Should return no output if all aggregates are healthy

storage aggregate show -raidstatus !*normal* -fields raidstatus
# Read any line that this shows
```

### Volume Health

![Volume Health](../../../../../assets/storage-netapp-ontap-hc-volume-health.svg)

```bash
volume show -state !online
# Should return no output under normal conditions

volume show -percent-used >85 -fields percent-used,available
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: invalid field name "state"` | Verify the field name is correct for your ONTAP version; use `volume show -fields ?` to list available fields. |

### Interface Health

![Interface Health](../../../../../assets/storage-netapp-ontap-hc-interface-health.svg)

```bash
network interface show -status-oper down
# Any interfaces down should be investigated
```

### EMS Events (Recent Errors)

![EMS Events (Recent Errors)](../../../../../assets/storage-netapp-ontap-hc-ems-events-recent-errors.svg)

```bash
event log show -severity EMERGENCY -time >1h
event log show -severity ALERT -time >1h
event log show -severity ERROR -time >1h
```


```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/event-log-show.html
```

## Pre-Change Checklist

- [ ] All nodes `health: true`
- [ ] HA pair connected, not in takeover
- [ ] No broken disks; spares available
- [ ] All aggregates online
- [ ] All volumes online
- [ ] No critical EMS events in past 24 hours

## Health Summary Table

| Component | Command | Expected |
|---|---|---|
| Cluster | `cluster show` | health: true |
| HA | `storage failover show` | Connected |
| Disks | `storage disk show -broken` | No output |
| Aggregates | `storage aggregate show -state !online` | No output |
| Volumes | `volume show -state !online` | No output |
| EMS | `event log show -severity EMERGENCY`, then the same with `ALERT` and `ERROR` | No events listed. A command error isn't a pass |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Ontap — Procedures](../procedures/)
- [Ontap — CLI Reference](../cli-reference/)
- [Ontap — Common Issues](../../troubleshooting/common-issues/)
