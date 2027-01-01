---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "Small read-only PowerCLI commands for vCenter: daily check, VM list, checks before a change, and a first look at a problem."
---
# vCenter — Scripts

<div class="kb-summary">
Small commands that only read: the daily check, a list of VMs, checks before a change, and a first look at a problem.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

!!! danger "Stop using the old scripts from this page"
    - **All of them** switched off the certificate check before they sent the password
    - **The VM report could never run:** it wrote to `$host`, a name that PowerShell keeps for itself
    - **The daily check** ignored some errors, so a check that failed could look fine

## Before you begin

- **PowerShell 7** with PowerCLI: [install it](../../powercli/deploy/index.md)
- **An account that can only read** is enough for this page
- **A valid vCenter certificate**

These commands were compared with [Broadcom's list](https://developer.broadcom.com/powercli/latest/products/vmwarevsphereandvsan), but **not run on a real vCenter**.

## Sign In

```powershell
Set-PowerCLIConfiguration -Scope Session -InvalidCertificateAction Fail -Confirm:$false
$ErrorActionPreference = 'Stop'
Connect-VIServer -Server vc.example.com
```

It asks for your name and password. **Never write them into a script.**

`$ErrorActionPreference = 'Stop'` matters: without it, a command that failed can look like "nothing found".

## Daily Check

Use [vsphere_health.ps1](../../powercli/operations/scripts.md#vsphere_healthps1). It checks HA, hosts, snapshots and datastores, and it tells you when it couldn't look. With vSAN, also use [vsan_health.ps1](../../vsan/operations/scripts.md#vsan_healthps1).

## List of VMs

Use the [VM inventory report](../../powercli/operations/scripts.md#vm-inventory-report).

## Space in Each Cluster

```powershell
Get-Cluster | ForEach-Object {
    $h = @(Get-VMHost -Location $_ -State Connected)
    [pscustomobject]@{
        Cluster  = $_.Name
        Hosts    = $h.Count
        CpuPct   = [math]::Round(100 * ($h | Measure-Object CpuUsageMhz -Sum).Sum / [math]::Max(1, ($h | Measure-Object CpuTotalMhz -Sum).Sum))
        MemPct   = [math]::Round(100 * ($h | Measure-Object MemoryUsageGB -Sum).Sum / [math]::Max(1, ($h | Measure-Object MemoryTotalGB -Sum).Sum))
    }
} | Format-Table -AutoSize
```

This is **one moment**, not a trend. And remember that the cluster must still fit if one host fails.

## Before a Change

Each command should show **nothing**:

```powershell
# Hosts that aren't simply connected
Get-VMHost | Where-Object { "$($_.ConnectionState)" -ne 'Connected' } | Select-Object Name, ConnectionState

# Datastores that can't be reached
Get-Datastore | Where-Object { "$($_.State)" -ne 'Available' } | Select-Object Name, State

# Tasks that are still running
Get-Task -Status Running | Select-Object Name, PercentComplete, StartTime

# Hosts without a time server
Get-VMHost | Where-Object { -not (Get-VMHostNtpServer -VMHost $_) } | Select-Object Name
```

Before you trust an empty answer, check that `(Get-VMHost).Count` shows the number of hosts that you expect.

## First Look at a Problem

```powershell
# Errors in the last 2 hours
Get-VIEvent -Start (Get-Date).AddHours(-2) -Types Error -MaxSamples 200 |
    Select-Object CreatedTime, UserName, FullFormattedMessage | Format-Table -Wrap

# Tasks that failed
Get-Task -Status Error | Select-Object Name, StartTime, FinishTime

# Alarms that are on now
$top = Get-Folder -NoRecursion
$top.ExtensionData.TriggeredAlarmState | ForEach-Object {
    [pscustomobject]@{
        Since  = $_.Time
        Status = $_.OverallStatus
        Alarm  = (Get-AlarmDefinition -Id $_.Alarm).Name
        Where  = (Get-View -Id $_.Entity).Name
    }
}
```

Write down the times first. Then look for the **first** error, not the loudest one.

## Sign Out

```powershell
Disconnect-VIServer -Server vc.example.com -Confirm:$false
```

## Verify

- The number of hosts and VMs is the one that you expect
- `$global:DefaultVIServers` is empty after you signed out

---

## See also

- [PowerCLI — Scripts](../../powercli/operations/scripts.md)
- [vCenter — CLI Reference](cli-reference.md)
- [vCenter — Procedures](procedures.md)
