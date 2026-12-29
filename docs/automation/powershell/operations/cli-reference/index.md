---
tags:
  - operations
  - powershell
description: "PowerShell commands for daily work: finding help, filtering, files, services, remoting, errors and PowerCLI, with the risky ones marked."
---
# PowerShell — CLI Reference

<div class="kb-summary">
The PowerShell commands you need most, and what each one does.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
g: "Get-..."
w: "Where-Object"
s: "Select-Object"
o: "Export-Csv"
g -> w: "All objects"
w -> s: "Some objects"
s -> o: "Some fields"
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** your own account for reading. Changing servers needs more rights
- **Changes:** commands that start with `Get-` only read. Before the others, add `-WhatIf` and look at what would happen
- **Names:** replace anything in `<angle_brackets>` with your own value

## Find Out How Something Works

```powershell
Get-Command -Noun Service
Get-Help Restart-Service -Examples
Get-Service | Get-Member
```

The last one shows which fields an object has.

## Filter and Sort

```powershell
Get-Service | Where-Object Status -eq 'Stopped' | Sort-Object Name
Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 Name, Id, WorkingSet
Get-ChildItem -Recurse -File | Measure-Object -Property Length -Sum
```

Filter as early as you can. `Get-ChildItem -Filter *.log` is much faster than `Where-Object` afterwards.

Put `Format-Table` only at the very end. After it, you can't export or filter any more.

## Files

```powershell
Import-Csv -Path .\servers.csv
Get-Service | Select-Object Name, Status | Export-Csv -Path .\services.csv -NoTypeInformation
Get-Content -Path .\settings.json -Raw | ConvertFrom-Json
$data | ConvertTo-Json -Depth 5 | Set-Content -Path .\out.json
Test-Path -Path .\out.json
```

`ConvertTo-Json` goes only two levels deep unless you add `-Depth`.

## See First, Then Change

```powershell
Remove-Item -Path .\old\*.log -WhatIf
Restart-Service -Name <service> -WhatIf
```

!!! warning "`-WhatIf` doesn't always protect you"
    It works only if the command supports it. Your own script supports it only if it says so. A script that doesn't know `-WhatIf` may simply **do the work**. See the [script template](../scripts/index.md#script-template).

## Other Computers

```powershell
Enter-PSSession -ComputerName <server>
Invoke-Command -ComputerName <server1>, <server2> -ScriptBlock { Get-Service -Name $Using:name }
$session = New-PSSession -ComputerName <server>
Copy-Item -Path .\file.txt -Destination 'C:\Temp\' -ToSession $session
Remove-PSSession $session
```

`$Using:name` takes a variable from your computer to the other one.

## Errors

Many errors **don't** stop a script. It goes on with the next line. Put this at the top of each script:

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
```

Then you can catch them:

```powershell
try {
    Get-Item -Path 'C:\missing.txt'
}
catch {
    Write-Warning "Failed: $($_.Exception.Message)"
}
```

Programs such as `robocopy` don't cause an error by themselves. Check their code after each call:

```powershell
$LASTEXITCODE
Get-Error -Newest 1
```

For `robocopy`, 0 to 7 means that it worked.

## VMware PowerCLI

```powershell
Connect-VIServer -Server <vcenter>
Get-VM | Where-Object PowerState -eq 'PoweredOn' | Select-Object Name, NumCpu, MemoryGB, VMHost
Get-VMHost | Select-Object Name, ConnectionState, Version
Get-Datastore | Select-Object Name, FreeSpaceGB, CapacityGB
Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeGB
Get-VIEvent -Start (Get-Date).AddHours(-24) -MaxSamples 1000
Disconnect-VIServer -Server <vcenter> -Confirm:$false
```

- These only read
- If it warns about the certificate, add your company's CA to your computer. Don't set `InvalidCertificateAction` to `Ignore`: then nobody checks who gets your password
- For changes, use the [PowerCLI pages](../../../../virtualization/vmware/products/powercli/index.md), and always test with `-WhatIf`

## See also

- [Script template](../scripts/index.md)
- [Procedures](../procedures/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
