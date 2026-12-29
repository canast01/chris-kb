---
tags:
  - operations
  - powershell
description: "A safe PowerShell script template with test mode, log and exit codes, plus read-only scripts for servers, disks, services and certificates."
---
# PowerShell — Scripts

<div class="kb-summary">
A safe template, and small scripts that you can use today.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
a: "Read the input"
b: "Check it"
c: "Do one item\nat a time"
d: "Log the result"
e: "Exit code"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** the reports need an account that can log in to the servers with remoting. Use one without extra rights if you can
- **Changes:** the reports only read. The template restarts a service, and does so only without `-WhatIf`
- **Names:** replace anything in `<angle_brackets>` with your own value

## Script Template

This script restarts one service on a list of servers. Use its **shape** for your own work.

```powershell
#Requires -Version 7.4
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory)] [ValidateScript({ Test-Path -Path $_ })] [string] $ServerList,
    [Parameter(Mandatory)] [string] $ServiceName,
    [ValidateRange(1, 50)] [int] $MaxServers = 10
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$servers = @(Get-Content -Path $ServerList | ForEach-Object { $_.Trim() } | Where-Object { $_ })
if ($servers.Count -eq 0) { Write-Warning 'The list is empty.'; exit 2 }
if ($servers.Count -gt $MaxServers) {
    Write-Warning "The list has $($servers.Count) servers. The limit is $MaxServers."
    exit 2
}

$failed = 0
foreach ($server in $servers) {
    if (-not $PSCmdlet.ShouldProcess($server, "Restart service $ServiceName")) { continue }
    try {
        Invoke-Command -ComputerName $server -ScriptBlock {
            $ErrorActionPreference = 'Stop'
            Restart-Service -Name $Using:ServiceName
            (Get-Service -Name $Using:ServiceName).WaitForStatus('Running', '00:01:00')
        }
        Write-Output "$(Get-Date -Format s) OK $server"
    }
    catch {
        $failed++
        Write-Output "$(Get-Date -Format s) FAILED $server $($_.Exception.Message)"
        break
    }
}

if ($failed -gt 0) { exit 1 }
exit 0
```

Why it's safe:

- **`SupportsShouldProcess`** makes `-WhatIf` work. Everything that changes something is behind `ShouldProcess`
- **`ConfirmImpact = 'High'`** makes it ask before each server. In a scheduled task, add `-Confirm:$false`
- **`$MaxServers`** stops a wrong list from reaching every server
- **`break`** stops at the first failure, so that a mistake doesn't spread
- **The exit code** tells the Task Scheduler what happened: 0 is good, 1 is a failure, 2 is wrong input

Test it like this:

```powershell
.\Restart-ServiceOnServers.ps1 -ServerList .\servers.txt -ServiceName <service> -WhatIf
```

!!! warning "Check that a script knows `-WhatIf`"
    Before you trust `-WhatIf`, look for `SupportsShouldProcess` at the top, and for `ShouldProcess` around **every** change. A simple script without `CmdletBinding` ignores `-WhatIf`, and does the real work.

## Server Report

It only reads. It shows the last start, the free memory and the free space on `C:`.

```powershell
$servers = Get-Content -Path .\servers.txt
$report = Invoke-Command -ComputerName $servers -ErrorAction SilentlyContinue -ErrorVariable failed -ScriptBlock {
    $os = Get-CimInstance -ClassName Win32_OperatingSystem
    $disk = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='C:'"
    [pscustomobject]@{
        Server       = $env:COMPUTERNAME
        OS           = $os.Caption
        LastStart    = $os.LastBootUpTime
        FreeMemoryGB = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
        FreeDiskPct  = [math]::Round(100 * $disk.FreeSpace / $disk.Size, 1)
    }
}
$report | Select-Object Server, OS, LastStart, FreeMemoryGB, FreeDiskPct |
    Export-Csv -Path .\report.csv -NoTypeInformation
$failed | ForEach-Object { Write-Warning "No answer: $($_.TargetObject)" }
```

Always look at the servers that didn't answer. A report without them looks better than the truth.

## Services That Should Run but Don't

```powershell
Invoke-Command -ComputerName (Get-Content -Path .\servers.txt) -ScriptBlock {
    Get-CimInstance -ClassName Win32_Service -Filter "StartMode='Auto' AND State<>'Running'" |
        Select-Object Name, DisplayName, State, ExitCode
} | Select-Object PSComputerName, Name, State, ExitCode
```

Some of these are normal. Services with a trigger start only when they're needed. Look at the reason before you start one.

## Certificates That End Soon

```powershell
Invoke-Command -ComputerName (Get-Content -Path .\servers.txt) -ScriptBlock {
    Get-ChildItem -Path Cert:\LocalMachine\My |
        Where-Object NotAfter -lt (Get-Date).AddDays(30) |
        Select-Object Subject, NotAfter, Thumbprint
} | Sort-Object NotAfter | Select-Object PSComputerName, Subject, NotAfter, Thumbprint
```

## Call a Web API

```powershell
$token = Get-Secret -Name '<secret_name>'
$answer = Invoke-RestMethod -Uri 'https://<server>/<path>' -Authentication Bearer -Token $token `
    -TimeoutSec 30 -MaximumRetryCount 3 -RetryIntervalSec 5
```

- This needs PowerShell 7, and the `SecretManagement` module with a vault. See [Authentication](../../security/authentication/index.md)
- Without `-TimeoutSec`, a call can wait for a very long time
- Retry only calls that read. A second `POST` may create a second object

## Verify

- With `-WhatIf`, nothing changed on the target
- A wrong server name in the list gives a clear message and an exit code that isn't 0
- Someone else can read the log and understand what happened

## See also

- [Windows Server scripts](../../../../compute/windows-server/operations/scripts/index.md)
- [PowerCLI scripts](../../../../virtualization/vmware/products/powercli/operations/scripts.md)
- [Procedures](../procedures/index.md)
