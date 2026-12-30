---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Daily vSphere checks with PowerCLI and ESXCLI: hosts, clusters, datastores, vSAN, snapshots, alarms and backups."
---
# Daily Health Check

<div class="kb-summary">
Check vSphere once a day with commands. Every command here only reads.

*Applies to: vSphere 8.0*
</div>

Prefer to click? Use the [Morning Health Check](../morning-health-check/index.md) instead. You don't need both.

```d2
direction: right

a: "1. Hosts\nand clusters"
b: "2. Datastores"
c: "3. vSAN"
d: "4. VMs and\nsnapshots"
e: "5. Alarms"
f: "6. Backups"
a -> b -> c -> d -> e -> f
```

## Before you begin

- **Access:** a read-only role in vCenter, SSH to one vSAN host, and rights to read backup jobs
- **Connect:** `Connect-VIServer <vcenter>`. It asks for your password
- **Know what's normal:** which VMs should be off, and which hosts are in maintenance

## 1. Hosts and Clusters

```powershell
Get-VMHost | Where-Object { $_.ConnectionState -ne "Connected" } | Select-Object Name, ConnectionState
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel
```

The first command should return **nothing**, except hosts in planned maintenance. `HAEnabled` should be `True` on every production cluster.

## 2. Datastores

```powershell
Get-Datastore | Where-Object { $_.CapacityGB -gt 0 -and $_.FreeSpaceGB / $_.CapacityGB -lt 0.20 } |
    Select-Object Name, Type,
        @{N="FreeGB";  E={[math]::Round($_.FreeSpaceGB, 1)}},
        @{N="FreePct"; E={[math]::Round($_.FreeSpaceGB / $_.CapacityGB * 100, 1)}}
```

This lists datastores with less than 20% free. That's a common starting point, not a VMware limit. **Judge vSAN by its own thresholds:** [Capacity Review](capacity-review.md).

## 3. vSAN

On any host in the cluster:

```bash
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

- The first command shows **green** for each test. For details of one test: `esxcli vsan health cluster get -t "<test name>"`
- In the second, all objects are in the `healthy` row, and `inaccessible` is **0** ([KB 326551](https://knowledge.broadcom.com/external/article/326551))
- In the third, `Total Number Of Resyncing Objects` is **0**, or falls each time you look

Something else? See [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md).

## 4. VMs and Snapshots

```powershell
Get-VM | Where-Object { $_.PowerState -ne "PoweredOn" } | Select-Object Name, PowerState
```

Compare it with your list of VMs that should be off. Then find snapshots older than three days:

```powershell
Get-VM | Get-Snapshot | Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, @{N="SizeGB"; E={[math]::Round($_.SizeGB, 1)}}
```

Don't delete one before you know who owns it: [Snapshot Cleanup](../runbooks/snapshot-cleanup.md).

## 5. Alarms

```powershell
$root = Get-View (Get-View ServiceInstance).Content.RootFolder
$root.TriggeredAlarmState | ForEach-Object {
    [PSCustomObject]@{
        Object       = (Get-View $_.Entity).Name
        Alarm        = (Get-View $_.Alarm).Info.Name
        Status       = $_.OverallStatus
        Since        = $_.Time
        Acknowledged = $_.Acknowledged
    }
} | Sort-Object Status, Since
```

Every red alarm needs an owner: [Alert Review](alert-review.md).

## 6. Backups

With Veeam, on the backup server:

```powershell
$since = (Get-Date).AddHours(-24)
Get-VBRBackupSession | Where-Object { $_.CreationTime -ge $since -and $_.Result -ne "Success" } |
    Select-Object Name, CreationTime, EndTime, State, Result
```

- A job that is still running also appears here
- A job that **didn't start** doesn't appear. Compare with your list of jobs
- Agent jobs have their own command, `Get-VBRComputerBackupJobSession`

Other products: [Backup Failure](../runbooks/backup-failure.md).

## Verify

- [ ] Each check was done, and its result written down
- [ ] Every problem has a ticket and an owner

## See also

- [Morning Health Check](../morning-health-check/index.md)
- [Alert Review](alert-review.md)
- [Capacity Review](capacity-review.md)
