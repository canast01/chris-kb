---
tags:
  - internals
  - vmware
  - vsan
  - vsphere-8
description: "vSAN tracks health for each component. An absent component gets 60 minutes to come back before vSAN rebuilds it. A degraded one is rebuilt at once."
---
# vSAN Cluster Health

<div class="kb-summary">
vSAN tracks health for each component. An **absent** component might come back, so vSAN waits 60 minutes before rebuilding it. A **degraded** component has failed for good, so vSAN rebuilds it at once. Resync throttle and proactive rebalance are tunable for operational control.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "Active" {shape: rectangle}
q: "What did\nvSAN detect?" {shape: diamond}
b: "Absent\nmight come back" {shape: rectangle}
e: "Degraded\npermanent failure" {shape: rectangle}
t: "Back within\n60 minutes?" {shape: diamond}
r: "Rebuild on\nother hosts or disks" {shape: rectangle}
c: "Copy the changes it missed" {shape: rectangle}

a -> q: "component lost"
q -> b: "host or network down"
q -> e: "device failed"
b -> t
t -> c: "Yes"
t -> r: "No"
e -> r: "starts at once"
c -> a
r -> a
```

## Health Checks Taxonomy

vSAN Health Service categorizes checks across five domains, accessible via **vSAN → Monitor → Health Service**:

| Domain | Example checks | Action on failure |
|--------|---------------|-------------------|
| Hardware compatibility | HCL compliance, driver version, firmware version | Update driver/firmware or replace hardware |
| Network | MTU consistency, multicast connectivity, vmknic configuration | Fix MTU mismatch, check switch multicast config |
| Data | Object health, component health, resync status | Rebuild degraded objects, expand capacity |
| Performance | Latency, throughput, IOPS per disk group | Identify hot disks, rebalance, add capacity |
| Limits | Host count, disk count, object count vs. maximums | Scale out or redistribute objects |

All health check results are also available via PowerCLI:

```powershell
Get-VsanCluster | Get-VsanHealthSummary
Get-VsanCluster | Get-VsanHealthSummary -FetchFromCache:$false  # force refresh
```

## Component State Machine

Each vSAN object (VMDK, swap, namespace) is decomposed into **components** distributed across disk groups according to the storage policy (e.g., FTT=1 with RAID-1 = 2 data components + 1 witness).

| State | Meaning | Object accessibility |
|-------|---------|---------------------|
| ACTIVE | Component on-disk and accessible | Object fully accessible if quorum met |
| ABSENT | Component host or disk temporarily offline | Object accessible if quorum met; watch timer |
| DEGRADED | Permanent failure, such as a failed device; the rebuild starts at once, with no 60-minute wait | Object accessible but not fully protected |
| REBUILDING | New component being written on alternate disk group | Object accessible; protection restoring |
| STALE | Component is back but missed some changes | Doesn't count until vSAN has brought it up to date |

**Quorum rule**: a vSAN object is accessible when more than 50% of its votes are from ACTIVE components. ABSENT components do not count. The witness component counts as 1 vote to break ties.

## Rebuild Trigger: Object Repair Timer

CLOM (Cluster Level Object Manager) rebuilds **absent** components after a delay, 60 minutes by default. The delay doesn't apply to **degraded** components. VMware recommends keeping the default. See [Failure States of vSAN Components](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/7-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/failure-handling-in-virtual-san/component-failure-states-in-virtual-san.html).

```bash
# View current setting (per-host; check on one host)
esxcli system settings advanced list -o /VSAN/ClomRepairDelay

# Change delay to 30 minutes (value in minutes)
esxcli system settings advanced set -o /VSAN/ClomRepairDelay -i 30
```


```text title="Expected output"
Path: /VSAN/ClomRepairDelay
   Type: integer
   Int Value: 60
   Default Int Value: 60
   Min Value: 1
   Max Value: 1440
   Description: Delay in minutes before VSAN initiates component repair after detection

(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option or setting '/VSAN/ClomRepairDelay'` | Verify the option path is correct and the host is running vSAN; check with `esxcli system settings advanced list | grep -i clom` to confirm availability. |
    | `Error: Integer value 30 is out of range [1, 1440]` | Use a value between 1 and 1440 minutes; for example, use `1440` for 24 hours instead of exceeding the maximum. |
| Parameter | Default | Range | Notes |
|-----------|---------|-------|-------|
| `ClomRepairDelay` | 60 min | 0–1440 min | 0 = immediate rebuild; 1440 = 24 h delay |

Setting a shorter delay increases rebuild traffic but reduces exposure window. Keep the default for normal use. If you need a rebuild sooner, use **Repair objects immediately** in the vSphere Client.

## Resync Throttle

Rebuild and rebalance operations compete for disk and network I/O with VM workloads. Throttle resync via:

```bash
# View current resync IOPS limit
esxcli vsan cluster get | grep -i resync

# Set resync IOPS limit to 1000 IOPS (0 = unlimited)
esxcli vsan cluster set --resync-iops-limit 1000

# Per host via advanced config
esxcli system settings advanced set -o /VSAN/ResyncIopsLimit -i 1000
```


```text title="Expected output"
Resync IOPS Limit: 0
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown option --resync-iops-limit` | Use the per-host advanced config method instead, as `esxcli vsan cluster set` may not support this parameter in your vSAN version. |
    | `Error: Unknown advanced option '/VSAN/ResyncIopsLimit'` | Verify the correct option path with `esxcli system settings advanced list | grep -i resync` and use the exact path returned. |
| Setting | Default | Recommended during production peak |
|---------|---------|-------------------------------------|
| ResyncIopsLimit | 0 (unlimited) | 500–2000 IOPS depending on workload sensitivity |

Monitor resync progress in **vSAN → Monitor → Resyncing Objects** or:

```bash
esxcli vsan debug object list | grep -i resync
```


```text title="Expected output"
Object UUID                          Congestion  ResyncObjects  NumMembers
52a4c8f1-1234-5678-90ab-cdef12345678       0              1           3
7f8e9d0c-abcd-ef01-2345-6789abcdef01       0              2           3
a1b2c3d4-5678-90ab-cdef-1234567890ab       0              0           3
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Unknown command or namespace vsan` | Ensure VSAN is licensed and enabled on the ESXi host, and verify the host is part of an active vSAN cluster. |
    | `Permission denied` | Run the command with root privileges or ensure your user account has the required vSAN diagnostic permissions on the ESXi host. |
## Object Health Inspection

Inspect per-object component placement and health:

```bash
# List all objects with health state
esxcli vsan debug object list

# Filter for non-healthy objects
esxcli vsan debug object list | grep -v "^Component\|ACTIVE"

# Get detail on a specific object UUID
esxcli vsan debug object list -u <OBJECT_UUID>
```

```powershell
# PowerCLI: get all degraded objects
Get-VsanObject -Cluster (Get-Cluster "cluster-name") | Where-Object {$_.HealthState -ne "Healthy"}
```

## Disk Group Health

vSAN disk groups consist of one cache disk + one or more capacity disks. Failure domains differ by component type:

| Failure type | Impact | Recovery |
|-------------|--------|----------|
| Cache disk failure | Entire disk group goes offline (all capacity disks in that group lose cache path) | Replace cache disk; disk group re-joins automatically after replacement |
| Capacity disk failure | Single component loss per affected object | CLOM rebuilds affected components on other disk groups |
| Host failure | All disk groups on that host go ABSENT | CLOM rebuilds all affected components after `ClomRepairDelay` |
| Disk group full | New objects cannot be placed on that disk group | Proactive rebalance, delete orphaned objects, or add capacity |

All-flash vSAN uses the cache disk exclusively for write buffering (100% write cache). Disk group failure on an all-flash cluster does not cause read cache loss (capacity disks are read directly).

## Proactive Rebalance

Proactive rebalance redistributes components to equalize disk space utilization across disk groups without waiting for degraded state.

```bash
# Trigger proactive rebalance
esxcli vsan storage rebalance start

# Check rebalance status
esxcli vsan storage rebalance status

# Stop rebalance
esxcli vsan storage rebalance stop
```


```text title="Expected output"
Rebalance operation started successfully.
Rebalance UUID: 550e8400-e29b-41d4-a716-446655440000

Rebalance Status:
  UUID: 550e8400-e29b-41d4-a716-446655440000
  State: In Progress
  Start Time: 2024-01-15 14:32:18 UTC
  Estimated Completion: 2024-01-15 16:45:00 UTC
  Objects Processed: 2847 / 5234
  Data Moved (GB): 1248.5
  Current Throughput (MB/s): 42.3

Rebalance operation stopped successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Rebalance operation already in progress` | Wait for the current rebalance to complete or stop it first with `esxcli vsan storage rebalance stop`. |
    | `Error: VSAN cluster is not in a healthy state` | Resolve cluster health issues (failed disks, network partitions) before initiating rebalance using `esxcli vsan cluster get`. |
Rebalance triggers automatically if any disk group exceeds **80% full** while the cluster average is significantly lower. Threshold configurable in advanced settings.

## vSAN Health Check Procedure

**1. UI health check:**

1. Navigate to **vSAN Cluster → Monitor → Health Service**.
2. Click **Retest** to force a fresh evaluation.
3. Review any red or yellow items; expand for remediation guidance.
4. Check **Resyncing Objects** tab for in-progress rebuilds.

**2. PowerCLI health check:**

```powershell
Connect-VIServer -Server vcenter.corp.local
$cluster = Get-Cluster "vSAN-Cluster"
$health = Get-VsanHealthSummary -Cluster $cluster -FetchFromCache:$false
$health | Where-Object {$_.OverallHealthState -ne "green"} | Format-Table -AutoSize
```

**3. ESXi CLI health check:**

```bash
# Component health from ESXi host
esxcli vsan health cluster list

# Disk health
esxcli vsan storage list

# Network partition check
esxcli vsan cluster get
```


```text title="Expected output"
Cluster UUID: 52d4a8f1-7c3e-4d92-b1a2-9f8e2c1d5a3b
Cluster Health: Healthy
Component Health:
  Memory: Healthy
  Network: Healthy
  Physical Disks: Healthy
  Data: Healthy
  Congestion: Healthy

Disk Group 1:
  UUID: 7a2f1e8c-9d4b-4c6a-8f3e-1b5d2a9c4e7f
  State: Healthy
  Capacity: 1.8 TB
  Used: 847 GB
  Physical Disks: 3 (all healthy)

Cluster Information:
  Enabled: true
  Node Count: 4
  Network Partition: No
  Quorum: Achieved
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `esxcli: Unknown command or namespace vsan` | Ensure VSAN is licensed and enabled on the cluster; run `esxcli vsan cluster get` to verify VSAN is initialized. |
    | `Error: Unable to connect to vSAN cluster` | Verify the ESXi host is part of an active VSAN cluster and network connectivity exists between cluster nodes. |
## Common Health Check Failures

| Health Check | Failure Cause | Remediation |
|--------------|--------------|-------------|
| MTU check failed | vmknic or physical switch MTU mismatch | Set all vSAN VMkernel adapters and switch ports to 9000 MTU |
| vSAN HCL DB up to date | Offline cluster cannot reach HCL server | Download HCL DB offline, upload via VCSA VAMI |
| No disk format upgrade | Cluster upgraded but on-disk format not updated | Upgrade on-disk format from vSAN Configuration UI |
| vSAN cluster health alarm | Object count ≥ component limit | Delete stale snapshots, consolidate VMDKs, add hosts |
| Performance degraded | Hot disk (single disk serving disproportionate I/O) | Proactive rebalance; check VM storage policy compliance |
| Resync bandwidth capped | Rebuild taking too long | Temporarily increase ResyncIopsLimit or schedule maintenance window |
