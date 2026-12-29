---
tags:
  - windows
  - operations
description: "Three read-only PowerShell scripts for Windows Server: a health report for many servers, certificates that expire soon, and local administrators."
---
# Windows Server — Scripts

<div class="kb-summary">
Three read-only PowerShell scripts for checking many servers at once.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "servers.txt"
b: "Script on your admin computer"
c: "Each server, over WinRM"
d: "CSV report"
a -> b
b -> c: "asks"
c -> b: "answers"
b -> d
```

!!! warning "Test these first"
    The scripts weren't run or tested on real servers. Read them, then try them on one test server.

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** administrator on each server, and PowerShell remoting open from your computer
- **Changes:** the scripts only read. They write a report on your own computer
- **Names:** replace anything in `<angle brackets>` with your own value

- Put one server name on each line of `servers.txt`
- The scripts work in Windows PowerShell 5.1
- If script running is blocked, ask how your company signs scripts. Don't turn the protection off

## Health Report

Shows the last restart, the fullest drive, a waiting restart and stopped services.

```powershell
$servers = Get-Content .\servers.txt
$report = Invoke-Command -ComputerName $servers -ErrorVariable failed -ErrorAction SilentlyContinue -ScriptBlock {
    $os   = Get-CimInstance Win32_OperatingSystem
    $disk = Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' |
        Where-Object Size | Sort-Object { $_.FreeSpace / $_.Size } | Select-Object -First 1
    $cbs  = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending'
    $wu   = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired'
    [pscustomobject]@{
        Server      = $env:COMPUTERNAME
        Version     = $os.Caption
        LastRestart = $os.LastBootUpTime
        FreeMemPct  = [math]::Round(100 * $os.FreePhysicalMemory / $os.TotalVisibleMemorySize)
        FullestDisk = $disk.DeviceID
        FreePct     = [math]::Round(100 * $disk.FreeSpace / $disk.Size)
        RestartWait = (Test-Path $cbs) -or (Test-Path $wu)
        Stopped     = (Get-CimInstance Win32_Service -Filter "StartMode='Auto' AND State<>'Running'").Name -join ' '
    }
}
$report | Select-Object * -ExcludeProperty RunspaceId, PSComputerName | Export-Csv .\health.csv -NoTypeInformation
$report | Sort-Object FreePct | Format-Table Server, FreePct, FreeMemPct, RestartWait, LastRestart
$failed | ForEach-Object { Write-Warning $_ }
```

The warnings at the end are the servers that **didn't answer**. They aren't in the report.

## Certificates That Expire Soon

```powershell
$days = 60
Invoke-Command -ComputerName (Get-Content .\servers.txt) -ArgumentList $days -ScriptBlock {
    param($days)
    Get-ChildItem Cert:\LocalMachine\My |
        Where-Object NotAfter -lt (Get-Date).AddDays($days) |
        Select-Object Subject, Thumbprint, NotAfter
} | Sort-Object NotAfter | Format-Table PSComputerName, NotAfter, Subject, Thumbprint
```

It also lists certificates that have already expired. An old one that nothing uses is harmless.

## Who Is a Local Administrator

```powershell
Invoke-Command -ComputerName (Get-Content .\servers.txt) -ScriptBlock {
    Get-LocalGroupMember -Group Administrators | Select-Object Name, ObjectClass, PrincipalSource
} | Sort-Object PSComputerName | Export-Csv .\local-admins.csv -NoTypeInformation
```

`Get-LocalGroupMember` can fail if the group contains an account that was deleted. On that server, use `net localgroup Administrators`.

## Run a Script Every Day

See [Create a scheduled task](../procedures/index.md#create-a-scheduled-task). Never put a password in a script. Use a [managed service account](../../security/authentication/index.md#service-accounts).

## See also

- [Windows Server — Health checks](../health-checks/index.md)
- [Windows Server — CLI Reference](../cli-reference/index.md)
- [Invoke-Command (microsoft.com)](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/invoke-command)
