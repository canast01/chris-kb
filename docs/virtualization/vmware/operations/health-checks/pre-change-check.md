---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Checks to do before you change vSphere: health, backups, versions, and a way back. Stop if one fails."
---
# Pre-Change Checks

<div class="kb-summary">
Check that vSphere is healthy **before** you change it. If something is already broken, fix that first.

*Applies to: vSphere 8.0*
</div>

```d2
direction: right

h: "Healthy?"
b: "Backup\nworks?"
w: "Way back\nwritten down?"
s: "Save the\nstate now"
go: "Start"
stop: "Stop" {shape: oval}
h -> b -> w -> s -> go: yes
h -> stop: no
b -> stop: no
w -> stop: no
```

## Before you begin

- **Access:** read access to vCenter, and SSH to the hosts you'll change
- **When:** run it the day before, and again just before you start
- **Connect:** `Connect-VIServer <vcenter>`

## 1. Hosts, Clusters and Alarms

```powershell
Get-VMHost | Select-Object Name, ConnectionState
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel
```

Then list the alarms:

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

**Is there room?** If you'll empty a host, the other hosts must be able to run its VMs: [Host Evacuation](../runbooks/host-evacuation.md).

## 2. Storage

```powershell
Get-Datastore | Where-Object { $_.CapacityGB -gt 0 -and $_.FreeSpaceGB / $_.CapacityGB -lt 0.20 } |
    Select-Object Name, Type,
        @{N="FreeGB";  E={[math]::Round($_.FreeSpaceGB, 1)}},
        @{N="FreePct"; E={[math]::Round($_.FreeSpaceGB / $_.CapacityGB * 100, 1)}}
```

On each host you'll change, look for dead paths. The answer should be **0**:

```bash
esxcli storage core path list | grep -c "State: dead"
```

More: [Storage Path Validation](../runbooks/storage-path-validation.md).

## 3. vSAN

```bash
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

- The first command shows **green** for each test. For details of one test: `esxcli vsan health cluster get -t "<test name>"`
- In the second, all objects are in the `healthy` row, and `inaccessible` is **0** ([KB 326551](https://knowledge.broadcom.com/external/article/326551))
- In the third, `Total Number Of Resyncing Objects` is **0**, or falls each time you look

**Wait until no resync is running** before you put a host in maintenance mode.

## 4. Snapshots

```powershell
Get-VM | Get-Snapshot | Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, @{N="SizeGB"; E={[math]::Round($_.SizeGB, 1)}}
```

## 5. Time and Names

On each host you'll change:

```bash
esxcli system ntp get
ntpq -pn
```

- The first command must say `Time Synchronized: true`
- In the second, `reach` is **377** when the last eight checks worked, and `offset` is the time difference in **milliseconds** ([KB 312204](https://knowledge.broadcom.com/external/article/312204))
- After a restart, wait 10 to 15 minutes before you judge it ([KB 452978](https://knowledge.broadcom.com/external/article/452978))

Then test that names work in both directions:

```bash
nslookup <vcenter-name>
nslookup <vcenter-ip>
```

## 6. Backup and Way Back

- [ ] The last vCenter backup worked: [vCenter Backup](../runbooks/vcenter-backup.md)
- [ ] The VMs you'll touch have a good backup
- [ ] The way back is written down, and you know **how long it takes**
- [ ] You know the time at which you stop and go back
- [ ] The change is approved, and you know who to call

!!! warning "Not every change can be undone"
    Read the release notes and the upgrade guide first. If there's no way back, a tested backup is the only one.

## 7. Save the State

You'll compare with these files afterwards:

```powershell
$d = Get-Date -Format "yyyyMMdd-HHmm"
Get-VMHost | Select-Object Name, ConnectionState, Version, Build | Export-Csv "before-hosts-$d.csv" -NoTypeInformation
Get-VM | Select-Object Name, PowerState, VMHost | Export-Csv "before-vms-$d.csv" -NoTypeInformation
$global:DefaultVIServer | Select-Object Name, Version, Build
```

## Verify

- [ ] All seven checks are good, or each exception is accepted **in writing**
- [ ] The files are saved with the change

## See also

- [Post-Change Validation](post-change-validation.md)
- [Maintenance Window](../runbooks/maintenance-window.md)
- [ESXi Host Maintenance](../runbooks/esxi-host-maintenance.md)
