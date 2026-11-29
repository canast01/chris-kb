---
tags:
  - operations
  - security
description: "PowerShell automation using the psPAS module and the PVWA REST API. All automation uses a dedicated PVWA service account with the minimum required..."
---
# CyberArk — Scripts

<div class="kb-summary">
PowerShell automation using the `psPAS` module and the PVWA REST API. All automation uses a dedicated PVWA service account with the minimum required safe-level and administrative permissions. Never use a personal admin account for scheduled automation.

*Applies to: CyberArk PAM*
</div>

## Before you begin

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

## Automation Workflow

```d2
direction: right

schedTask: "Scheduled Task / CI-CD pipeline" {shape: rectangle}
authPVWA: "New-PASSession\n(svc-cyberark-api" {shape: rectangle}
doWork: "Task type" {shape: rectangle}
onboard: "Add-PASAccount\n(from CSV or IaC" {shape: rectangle}
rotReport: "Get-PASAccount\nfilter failed CPM status" {shape: rectangle}
safeAudit: "Get-PASSafe + Get-PASSafeMember\nexport to CSV" {shape: rectangle}
sessionInv: "Get-PASPSMRecording\ndate-range export" {shape: rectangle}
closeSess: "Close-PASSession" {shape: rectangle}
alertEmail: "Exit code\n(failure alert" {shape: rectangle}

schedTask -> authPVWA
authPVWA -> doWork
doWork -> onboard
doWork -> rotReport
doWork -> safeAudit
doWork -> sessionInv
onboard -> closeSess
rotReport -> alertEmail
alertEmail -> closeSess
safeAudit -> closeSess
sessionInv -> closeSess
```

---

## Prerequisites

```powershell
# Install psPAS module
Install-Module psPAS -Scope CurrentUser

# Authenticate to PVWA (CyberArk authentication)
$credential = Get-Credential  # svc-cyberark-api
New-PASSession -BaseURI "https://pvwa.corp.example.com" -Credential $credential -Type CyberArk

# Authenticate using LDAP / AD credentials
New-PASSession -BaseURI "https://pvwa.corp.example.com" -Credential $credential -Type LDAP

# Close session when done
Close-PASSession
```

---

## Account Onboarding

```powershell
# Onboard a single account
$params = @{
    userName     = "svc-app01"
    address      = "db01.corp.example.com"
    accountName  = "db01-svc-app01"
    platformID   = "WinServerLocal"
    SafeName     = "APP-DB01-Accounts"
    secret       = (Read-Host "Account password" -AsSecureString)
    automaticManagementEnabled = $true
}
Add-PASAccount @params

# Bulk onboarding: don't keep passwords in a CSV file. Anyone with a copy can read them.
# Plan it with your CyberArk team, and test it with one account first.
# See https://pspas.pspete.dev/commands/Add-PASAccount
```

---

## Password Retrieval

```powershell
# Retrieve one account's password, for approved automation only
$ErrorActionPreference = "Stop"
$accounts = @(Get-PASAccount -safeName "APP-DB01-Accounts" -search "svc-app01" |
    Where-Object { $_.userName -eq "svc-app01" -and $_.address -eq "db01.corp.example.com" })

# Never guess which account to use
if ($accounts.Count -ne 1) { throw "Expected 1 account, found $($accounts.Count)" }

$psCredential = ($accounts[0] | Get-PASAccountPassword -Reason "<approved reason>").ToPsCredential($accounts[0].userName)
Invoke-Command -ComputerName "db01.corp.example.com" -Credential $psCredential -ScriptBlock {
    # task here
}
```

---

## Safe Management

```powershell
# Create a new safe
Add-PASSafe -SafeName "APP-NEWAPP-Accounts" `
  -Description "Managed accounts for NewApp" `
  -ManagingCPM "PasswordManager" `
  -NumberOfVersionsRetention 5

# Add a safe member with specific permissions
Add-PASSafeMember -SafeName "APP-NEWAPP-Accounts" `
  -MemberName "GG_CyberArk_NewApp_Owners" `
  -UseAccounts $true `
  -RetrieveAccounts $true `
  -ListAccounts $true `
  -AddAccounts $true `
  -UpdateAccountContent $true `
  -UpdateAccountProperties $true `
  -InitiateCPMAccountManagementOperations $true

# List all safes
Get-PASSafe | Select-Object SafeName, Description, ManagingCPM | Sort-Object SafeName

# Export safe membership audit (all safes, all members)
$report = Get-PASSafe | ForEach-Object {
    $safeName = $_.SafeName
    Get-PASSafeMember -SafeName $safeName | ForEach-Object {
        [PSCustomObject]@{
            Safe   = $safeName
            Member = $_.MemberName
            Type   = $_.MemberType
            UseAccounts = $_.Permissions.useAccounts
            RetrieveAccounts = $_.Permissions.retrieveAccounts
        }
    }
}
$report | Export-Csv "SafeMembership_Audit.csv" -NoTypeInformation
```

---

## CPM Rotation Status Report

```powershell
# List accounts whose password record hasn't changed in 90 days, or has no date.
# EXAMPLE: use your policy's number of days. Also run the failure check below.
$ErrorActionPreference = "Stop"
$cutoff = [DateTimeOffset]::UtcNow.AddDays(-90).ToUnixTimeSeconds()
$accounts = @(Get-PASAccount -limit 1000)
if ($accounts.Count -eq 0) { throw "UNKNOWN: no accounts returned. Check the login and its access." }

$report = @($accounts | Where-Object {
    -not $_.secretManagement.lastModifiedTime -or $_.secretManagement.lastModifiedTime -lt $cutoff
} | Select-Object name, safeName, address,
    @{N="Status"; E={ $_.secretManagement.status }},
    @{N="LastModified"; E={
        if ($_.secretManagement.lastModifiedTime) {
            [DateTimeOffset]::FromUnixTimeSeconds($_.secretManagement.lastModifiedTime).LocalDateTime
        } else { "UNKNOWN" }
    }})

$report | Export-Csv "Password_Age.csv" -NoTypeInformation
Write-Output "Checked $($accounts.Count) accounts that this login can see. To review: $($report.Count)"
```

---

## Session Recording Inventory

```powershell
# List PSM recordings for the last 7 days. See https://pspas.pspete.dev/commands/Get-PASPSMRecording
# Results can be limited, so check them against the web interface before an audit.
$ErrorActionPreference = "Stop"
$recordings = @(Get-PASPSMRecording -FromTime (Get-Date).AddDays(-7) -ToTime (Get-Date))
$recordings | Export-Csv "PSM_Recordings_$(Get-Date -Format 'yyyyMMdd').csv" -NoTypeInformation
Write-Output "Recordings returned: $($recordings.Count)"
```

---

## Failed Rotation Alert

```powershell
# Check for failed password changes, checks and reconciles (run it from your monitoring tool).
# Needs version 12.6 or later, and only checks accounts this login can see.
# See https://pspas.pspete.dev/commands/Get-PASAccount
# Exit codes: 0 = none found, 2 = failures found, 3 = UNKNOWN. Alert on 2 AND 3.
$ErrorActionPreference = "Stop"
$exitCode = 3
$loggedIn = $false
try {
    Import-Module psPAS
    # Create this file as the same Windows user, on the same computer, that runs the task
    $credential = Import-Clixml "C:\Scripts\CyberArk\svc-cyberark-api.cred"
    New-PASSession -BaseURI "https://pvwa.corp.example.com" -Credential $credential -Type CyberArk
    $loggedIn = $true

    # If this login can't see any accounts, "no failures" means nothing
    if (@(Get-PASAccount -limit 1000).Count -eq 0) { throw "no accounts returned" }

    $failed = @(foreach ($filter in "FailedChange", "FailedVerify", "FailedReconcile") {
        Get-PASAccount -savedFilter $filter |
            Select-Object @{N="Problem"; E={ $filter }}, name, safeName, address
    })
    if ($failed.Count -gt 0) {
        $failed | Format-Table -AutoSize | Out-String | Write-Output
        $exitCode = 2
    } else {
        Write-Output "OK: no failures found"
        $exitCode = 0
    }
} catch {
    Write-Output "UNKNOWN: $($_.Exception.Message)"
    $exitCode = 3
} finally {
    if ($loggedIn) {
        try { Close-PASSession } catch { Write-Output "WARNING: logout failed" }
    }
}
exit $exitCode
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [CyberArk — Procedures](../procedures/)
- [CyberArk — Health Checks](../health-checks/)
- [CyberArk — CLI Reference](../cli-reference/)
- [CyberArk — Backup and Restore](../backup-restore/)
- [CyberArk — Install and Upgrade](../install-upgrade/)
- [CyberArk — Common Issues](../../troubleshooting/common-issues/)
