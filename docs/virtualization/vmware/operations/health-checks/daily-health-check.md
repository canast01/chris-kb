---
tags:
  - operations
description: "Morning checks covering all components that can silently degrade overnight. Target: complete in under 15 minutes."
---
# Daily Health Check

<div class="kb-summary">
Morning checks covering all components that can silently degrade overnight. Target: complete in under 15 minutes.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
3_cluster_ha_drs: "3. Cluster HA / DRS" {shape: rectangle}
4_datastore_free_space: "4. Datastore Free Space" {shape: rectangle}
5_vsan_health: "5. vSAN Health" {shape: rectangle}
6_critical_vm_status: "6. Critical VM Status" {shape: rectangle}
7_active_alarms: "7. Active Alarms" {shape: rectangle}
8_backup_job_status: "8. Backup Job Status" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> 3_cluster_ha_drs
3_cluster_ha_drs -> 4_datastore_free_space
4_datastore_free_space -> 5_vsan_health
5_vsan_health -> 6_critical_vm_status
6_critical_vm_status -> 7_active_alarms
7_active_alarms -> 8_backup_job_status
8_backup_job_status -> generate_report
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## 3. Cluster HA / DRS

```powershell
# Check HA and DRS are enabled
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel

# Check active HA errors
Get-VIEvent -Types Error -MaxSamples 200 |
    Where-Object { $_.FullFormattedMessage -match "HA|DRS" } |
    Select-Object CreatedTime, FullFormattedMessage | Select-Object -First 10
```

## 4. Datastore Free Space

```powershell
# Flag datastores below 20% free
Get-Datastore | Where-Object { ($_.FreeSpaceGB / $_.CapacityGB) -lt 0.20 } |
    Select-Object Name,
        @{N="FreeGB"; E={ [math]::Round($_.FreeSpaceGB,1) }},
        @{N="CapGB";  E={ [math]::Round($_.CapacityGB,1) }},
        @{N="Free%";  E={ [math]::Round($_.FreeSpaceGB/$_.CapacityGB*100,1) }}
```

## 5. vSAN Health

```bash
# Run on any ESXi host in the vSAN cluster
esxcli vsan health cluster list | grep -v "Green\|healthy"

# Check for resyncing objects
esxcli vsan debug object list | grep -i "Resyncing\|Degraded\|Absent" | wc -l
```


```text title="Expected output"
Cluster Health Status:
  Cluster: vsan-prod-01
  Health: Yellow
  Component: Network Connectivity
  Status: Degraded
  Affected Nodes: 3
  Details: Unicast agent unreachable on host esx-04.lab.local

Object Resync Status:
42
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `esxcli: Unknown command or namespace vsan health cluster list` | Verify vSAN is licensed and enabled on the cluster; run `esxcli vsan cluster get` to confirm vSAN is active. |
    | `Unable to connect to the local host. Is the local host running?` | Ensure you are running the command directly on an ESXi host with SSH enabled, not from a remote management station. |
## 6. Critical VM Status

```powershell
# Check VMs with PoweredOff state (expected list should be known)
Get-VM | Where-Object { $_.PowerState -ne "PoweredOn" } |
    Select-Object Name, PowerState, Guest

# Check snapshots older than 3 days
Get-VM | Get-Snapshot | Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, SizeGB
```

## 7. Active Alarms

```powershell
# All triggered alarms at cluster and higher scope
Get-Folder "Datacenters" | Get-View |
    Select-Object -ExpandProperty TriggeredAlarmState |
    ForEach-Object {
        [PSCustomObject]@{
            Entity = (Get-View $_.Entity).Name
            Alarm  = (Get-View $_.Alarm).Info.Name
            Status = $_.OverallStatus
            Time   = $_.Time
        }
    } | Where-Object { $_.Status -ne "green" }
```

## 8. Backup Job Status

```powershell
# Veeam — check last 24h job results
Get-VBRJob | ForEach-Object {
    $last = Get-VBRRestorePoint -Job $_ | Sort-Object CreationTime -Descending | Select-Object -First 1
    [PSCustomObject]@{ Job = $_.Name; LastResult = $_.GetLastResult(); LastRun = $_.ScheduleOptions.LatestRunLocal }
} | Where-Object { $_.LastResult -ne "Success" }
```

## 9. Identity Source / SSO

```powershell
# Verify LDAP/AD identity source is reachable
Get-SsoAuthenticationSource | Select-Object Name, Type, Enabled
# Check for recent SSO errors in vCenter events
Get-VIEvent -MaxSamples 100 | Where-Object { $_.FullFormattedMessage -match "SSO\|identity\|LDAP" } |
    Select-Object -First 5 CreatedTime, FullFormattedMessage
```

## Daily Check Summary Template

| Area | Status | Notes |
|---|---|---|
| vCenter reachable | | |
| All hosts connected | | |
| HA/DRS enabled | | |
| No datastores < 20% free | | |
| vSAN health all green | | |
| No critical VM alarms | | |
| No stale snapshots | | |
| All backup jobs succeeded | | |
| Identity source healthy | | |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Alert Health Check](alert-review.md)
- [Capacity Review](capacity-review.md)
- [Management Access Check](management-access-check.md)
- [Virtualization Health Checks](index.md)
