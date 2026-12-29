---
tags:
  - operations
  - security
description: "PowerShell scripts for CyberArk with psPAS: add accounts, get a password safely, create Safes, list access, find old passwords and failed changes."
---
# CyberArk — Scripts

<div class="kb-summary">
PowerShell scripts for common CyberArk jobs.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
t: "Scheduled task"
l: "Sign in"
w: "Do one job"
o: "Sign out"
e: "Exit code\nto monitoring"
t -> l -> w -> o -> e
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** a CyberArk user only for scripts, with only the Safe rights that the job needs
- **Changes:** each script says if it changes something. Test in a test environment first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Prepare

```powershell
Install-Module psPAS -Scope CurrentUser
$credential = Get-Credential
New-PASSession -BaseURI "https://<pvwa>" -Credential $credential -type CyberArk
```

- Always end with `Close-PASSession`
- Test with one version of psPAS, and use this version on the server
- Never write a password in a script

## Add One Account

**Changes:** adds an account, and the CPM then manages it.

```powershell
$params = @{
    userName                   = "<user>"
    address                    = "<server>"
    platformID                 = "<platform>"
    SafeName                   = "<safe>"
    secret                     = (Read-Host "Password" -AsSecureString)
    automaticManagementEnabled = $true
}
Add-PASAccount @params
```

Use the option `name`, and not `accountName`, if you want to choose the name. `accountName` belongs to the old API, and doesn't work together with `secret`.

For many accounts, don't put passwords in a CSV file. Anyone with a copy can read them. Add the accounts with a password that nobody uses, and let the CPM **reconcile** them.

## Get One Password

**Changes:** nothing. The use is logged.

```powershell
$ErrorActionPreference = "Stop"
$accounts = @(Get-PASAccount -safeName "<safe>" -search "<user>" |
    Where-Object { $_.userName -eq "<user>" -and $_.address -eq "<server>" })

# Never guess which account to use
if ($accounts.Count -ne 1) { throw "Expected 1 account, found $($accounts.Count)" }

$login = ($accounts[0] | Get-PASAccountPassword -Reason "<why>").ToPsCredential($accounts[0].userName)
Invoke-Command -ComputerName "<server>" -Credential $login -ScriptBlock { hostname }
```

## Create a Safe

**Changes:** creates a Safe and gives a group access to **use** accounts, but not to see passwords.

```powershell
$ErrorActionPreference = "Stop"
Add-PASSafe -SafeName "<safe>" -Description "<what it is for>" `
  -ManagingCPM "<cpm_user>" -NumberOfVersionsRetention 5

Add-PASSafeMember -SafeName "<safe>" -MemberName "<group>" -SearchIn "<directory>" `
  -ListAccounts $true -UseAccounts $true -RetrieveAccounts $false
```

## Who Has Access?

**Changes:** nothing. Keep the file safe, because it shows an attacker where to look.

```powershell
$ErrorActionPreference = "Stop"
$safes = @(Get-PASSafe)
if ($safes.Count -eq 0) { throw "No Safes returned. Check the rights of this user." }

$report = foreach ($safe in $safes) {
    Get-PASSafeMember -SafeName $safe.safeName | ForEach-Object {
        [PSCustomObject]@{
            Safe             = $safe.safeName
            Member           = $_.memberName
            Type             = $_.memberType
            UseAccounts      = $_.permissions.useAccounts
            RetrieveAccounts = $_.permissions.retrieveAccounts
            ManageMembers    = $_.permissions.manageSafeMembers
        }
    }
}
$report | Export-Csv "Safe_Access.csv" -NoTypeInformation
Write-Output "Checked $($safes.Count) Safes that this user can see."
```

## Find Old Passwords

**Changes:** nothing. 90 days is an example. Use your own rule.

```powershell
$ErrorActionPreference = "Stop"
$cutoff = [DateTimeOffset]::UtcNow.AddDays(-90).ToUnixTimeSeconds()
$accounts = @(Get-PASAccount -limit 1000)
if ($accounts.Count -eq 0) { throw "UNKNOWN: no accounts returned. Check the rights of this user." }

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
Write-Output "Checked $($accounts.Count) accounts that this user can see. To review: $($report.Count)"
```

`lastModifiedTime` can also move when something else on the account changes. For an audit, look at the account's activity too.

## List Recordings

**Changes:** nothing.

```powershell
$ErrorActionPreference = "Stop"
$recordings = @(Get-PASPSMRecording -FromTime (Get-Date).AddDays(-7) -ToTime (Get-Date))
$recordings | Export-Csv "Recordings.csv" -NoTypeInformation
Write-Output "Recordings returned: $($recordings.Count)"
```

The list can be cut off. Compare the number with the website before you use it for an audit.

## Alert on Failed Changes

**Changes:** nothing. Run it from your monitoring. Exit codes: 0 = none found, 2 = failures, 3 = unknown. **Raise an alert on 2 and 3.**

```powershell
$ErrorActionPreference = "Stop"
$exitCode = 3
$loggedIn = $false
try {
    Import-Module psPAS
    # Create this file as the same Windows user, on the same computer, that runs the task
    $credential = Import-Clixml "<path>\cyberark-script-user.xml"
    New-PASSession -BaseURI "https://<pvwa>" -Credential $credential -type CyberArk
    $loggedIn = $true

    # If this user can't see any accounts, "no failures" means nothing
    if (@(Get-PASAccount -limit 1000).Count -eq 0) { throw "no accounts returned" }

    $failed = @(foreach ($filter in "FailedChange", "FailedVerify", "FailedReconcile", "DisabledPasswordByCPM") {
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
        try { Close-PASSession } catch { Write-Output "WARNING: sign-out failed" }
    }
}
exit $exitCode
```

To create the file, sign in as the Windows user that runs the task, and run `Get-Credential | Export-Clixml "<path>\cyberark-script-user.xml"`. Only this user, on this computer, can read the password in it.

## Verify

- Test each script with one account in a test Safe
- Run the alert with a wrong password file. It must end with 3
- The CyberArk log shows the script user, and nothing that you didn't expect

## See also

- [CLI reference](../cli-reference/index.md)
- [psPAS documentation](https://pspas.pspete.dev/)
