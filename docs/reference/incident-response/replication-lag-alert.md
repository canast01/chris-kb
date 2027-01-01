---
tags:
  - disaster-recovery
  - netapp
  - vmware
  - incident-response
search:
  boost: 1
description: "Response procedure for SnapMirror lag exceeding RPO targets, SRM replication alerts, or RecoverPoint RPO breach. Severity escalates to P1 the moment lag exceeds your documented RPO target."
---
# INC-004: Replication Lag / DR Gap Alert

*Applies to: All products*

<div class="kb-summary">
Response procedure for SnapMirror lag exceeding RPO targets, SRM replication alerts, or RecoverPoint RPO breach. Severity escalates to P1 the moment lag exceeds your documented RPO target.
</div>

![INC-004: Replication Lag / DR Gap Alert](../../assets/reference-incident-response-replication-lag-alert.svg)

> **Severity: P2** (lag increasing) → **P1** (RPO breached). Escalate immediately on RPO breach.

## Symptoms

- ONTAP SnapMirror alert: lag time exceeds configured threshold
- SRM alarm in vCenter: "Replication not meeting RPO"
- RecoverPoint RPO breach alert in vSphere Client
- Monitoring dashboard: replication lag trending upward
- Destination cluster shows stale `last-transfer-end-timestamp`

## Triage — Identify Scope and Severity

```bash
# ONTAP: list all SnapMirror relationships with lag and health
snapmirror show -fields source-path,destination-path,lag-time,healthy,state,unhealthy-reason

# Inspect a specific relationship
snapmirror show -source-path <svm>:<vol> \
  -fields lag-time,last-transfer-size,last-transfer-end-timestamp
```

Compare current lag to your RPO target:

| RPO Target | Lag | Severity |
|---|---|---|
| 1 hour | < 30 min | OK |
| 1 hour | 30–60 min | Warning — investigate now |
| 1 hour | > 60 min | **P1 — RPO Breach** |
| 4 hours | > 4 hours | **P1 — RPO Breach** |

## Diagnose Root Cause

Common causes: WAN bandwidth saturation, high source change rate, destination full, missed schedule window.

```bash
# Check intercluster LIF speed and utilisation
network interface show -service-policy default-intercluster -fields curr-node,curr-port,status-oper
network port show -fields link,speed-oper

# Check source volume change rate (delta between recent snapshots)
volume snapshot show -vserver <srcsvm> -volume <vol> -fields size,create-time

# Check destination aggregate space
volume show -vserver <dstsvm> -fields available,percent-used

# Check if a transfer is currently in progress
snapmirror show -fields status,total-progress,progress-last-updated
```

## Before You Change Replication

!!! danger "Forced update removed: it could copy damaged data to DR"
    Before you start an update or speed up replication, check the source for ransomware, corruption and accidental deletes. If you find any, or you aren't sure, **don't update the DR copy**. Protect both copies and involve the security team and data owner. Find the cause first. Don't run `break`, `resync`, `initialize`, `delete`, `release` or `abort` just to clear an error. Some of these can replace or remove data, or leave you without a working DR copy. Keep the data and snapshots at **both** sites. Work out which copy is correct, then contact the storage team and NetApp support. Use [the SnapMirror steps](../../storage/products/netapp/snapmirror/operations/procedures.md#resync-procedure) for your exact situation. This is a general safety rule, not a vendor procedure.

## Fix — Option A: Remove Throttle for Catch-Up

Use when throttle is limiting catch-up speed:

```bash
# Remove bandwidth throttle temporarily
snapmirror modify -destination-path <dstsvm:dstvol> -throttle 0

# After catching up, restore throttle
snapmirror modify -destination-path <dstsvm:dstvol> -throttle 100000
```

## Fix — Option B: Expand Destination Volume

Use when destination is full and blocking replication:

```bash
# Grow destination volume
volume modify -vserver <dstsvm> -volume <dstvol> -size +200g

# Confirm new space
volume show -vserver <dstsvm> -fields available -volume <dstvol>
```

## If RPO Is Breached

1. **Notify DR owner and IT management** — document breach start time and cause
2. **Assess exposure** — how much data is unprotected if a failover occurred right now?
3. **Don't force an update yet.** Check that the source data is good, and find out why replication is late
4. **Open change request** for root-cause fix (bandwidth, schedule, destination capacity)
5. **Document** breach in incident log: start time, end time, lag peak, cause, resolution

## Verify

```bash
# Confirm lag returned within RPO
snapmirror show -fields lag-time,healthy

# Confirm last successful transfer
snapmirror show -fields last-transfer-end-timestamp
```

Also confirm:
- SRM alarm cleared in vCenter
- RecoverPoint shows RPO met
- Monitoring dashboard returns to green

## Prevent Recurrence

- Set alert threshold at **50% of RPO** — catch problems while there's still recovery time
- Review transfer schedule vs. change rate on a monthly basis
- Maintain 20%+ free space headroom on destination volumes
- Size intercluster LIFs for peak change rate, not average

## See Also

- [ONTAP SnapMirror Operations](../../storage/products/netapp/snapmirror/operations/index.md)
- [DR Failover Runbook](../../storage/runbooks/dr-failover-vmware-srm-snapmirror.md)
- [VMware SRM Operations](../../virtualization/vmware/products/srm/operations/index.md)
- [Monitoring Thresholds Reference](../monitoring-thresholds/index.md)
