---
tags:
  - horizon
  - operations
  - vmware
description: "Scripts reference covering Get Session Count by Pool, Force Logoff Disconnected Sessions Older Than N Hours, Get All Desktops in Error State, Rebalance..."
---
# Horizon — Scripts

<div class="kb-summary">
Scripts reference covering Get Session Count by Pool, Force Logoff Disconnected Sessions Older Than N Hours, Get All Desktops in Error State, Rebalance Instant Clone Pool, Export Entitlement Report and 3 more sections.

*Applies to: Horizon 8.x*
</div>
![Horizon — Scripts](../../../../../assets/virtualization-vmware-horizon-operations-scripts.svg)

  Automation via PowerCLI / REST API

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Force Logoff Disconnected Sessions Older Than N Hours

```powershell
$thresholdHours = 4
$cutoff = (Get-Date).AddHours(-$thresholdHours)

$stale = Get-HVLocalSession | Where-Object {
    $_.SessionData.SessionState -eq "DISCONNECTED" -and
    $_.SessionData.DisconnectTime -lt $cutoff
}

Write-Host "Stale disconnected sessions: $($stale.Count)"

```

!!! danger "Logoff, reset and disconnect commands removed"
    Logging a user off or resetting a desktop can lose unsaved work, and some of these commands affected **every** session they found. Check the exact user, desktop and session. Ask the user to save their work and sign out. If you can't reach them, get approval from the service owner first. This is a general safety rule, not a vendor procedure.

---

## Get All Desktops in Error State

```powershell
$errors = Get-HVDesktop | Where-Object { $_.Base.BasicState -eq "ERROR" }

if ($errors.Count -gt 0) {
    Write-Warning "Desktops in ERROR state: $($errors.Count)"
    $errors | Select-Object -ExpandProperty Base |
        Select-Object Name, BasicState, @{N="Pool";E={$_.DesktopSummaryData.DesktopPoolCN}} |
        Format-Table -AutoSize
} else {
    Write-Host "No desktops in error state."
}
```

---

## Rebalance Instant Clone Pool

!!! danger "Script removed: it deleted every available desktop in the pool"
    It didn't ask for confirmation, so users could be left with no desktops. Don't delete desktops to clear an error. Keep them and the logs, and find the cause first: if it also stops new desktops from being created, the pool could be left with none. Check whether any desktop holds user data, and protect it. Then get help from the Horizon team or Omnissa support, and approval from the data owner. This is a general safety rule, not a vendor procedure.

---

## Export Entitlement Report

```powershell
$pools = Get-HVPool
$report = @()

foreach ($pool in $pools) {
    $entitlements = Get-HVEntitlement -ResourceType DESKTOP -ResourceId $pool.Id

    foreach ($ent in $entitlements) {
        $report += [PSCustomObject]@{
            Pool         = $pool.Base.Name
            DisplayName  = $pool.Base.DisplayName
            Principal    = $ent.UserOrGroupData.DisplayName
            PrincipalDN  = $ent.UserOrGroupData.AdDomain + "\" + $ent.UserOrGroupData.LoginName
            Type         = $ent.UserOrGroupData.GroupMembershipData.IsGroup ? "Group" : "User"
        }
    }
}

$report | Export-Csv -Path "horizon-entitlements-$(Get-Date -Format yyyyMMdd).csv" -NoTypeInformation
Write-Host "Exported $($report.Count) entitlement records"
```

---

## Bulk-Add AD Group Entitlements

```powershell
# Add multiple AD groups to a pool in one script
$poolName = "pool-win10-float"
$groups = @(
    "CORP\Horizon-Win10-Group1",
    "CORP\Horizon-Win10-Group2",
    "CORP\Horizon-Win10-Group3"
)

$pool = Get-HVPool -PoolName $poolName

foreach ($group in $groups) {
    $domain, $name = $group -split "\\"
    try {
        New-HVEntitlement -UserName $name -Domain $domain -ResourceName $poolName -Type DESKTOP
        Write-Host "Entitled: $group → $poolName"
    } catch {
        Write-Warning "Failed to entitle $group`: $_"
    }
}
```

---

## Get App Volumes Assignment Report

```powershell
# Requires App Volumes Manager REST API
$avmBase = "https://appvol-mgr.example.local"
$headers = @{ "Authorization" = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("admin:<password>")) }

$assignments = Invoke-RestMethod -Uri "$avmBase/cv_api/assignments" -Headers $headers
$assignments | Select-Object computer_name, user_name, appstack_name, status |
    Export-Csv "appvolumes-assignments-$(Get-Date -Format yyyyMMdd).csv" -NoTypeInformation
Write-Host "Exported $($assignments.Count) App Volumes assignments"
```

---

## Alert on Pools Below Minimum Available Desktops

```powershell
$minAvailableRatio = 0.10  # alert if less than 10% available

Get-HVPool | ForEach-Object {
    $pool = $_
    $desktops = Get-HVDesktop -PoolName $pool.Base.Name
    $total = $desktops.Count
    $available = ($desktops | Where-Object { $_.Base.BasicState -eq "AVAILABLE" }).Count

    if ($total -gt 0) {
        $ratio = $available / $total
        if ($ratio -lt $minAvailableRatio) {
            Write-Warning "LOW AVAILABILITY: Pool $($pool.Base.Name) — $available/$total available ($([math]::Round($ratio*100,1))%)"
        }
    }
}
```

---

## See also

- [Horizon — CLI Reference](../cli-reference/)
- [Horizon — Procedures](../procedures/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
