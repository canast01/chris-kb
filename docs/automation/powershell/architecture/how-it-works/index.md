---
tags:
  - architecture
  - powershell
description: "How PowerShell works: the two versions, objects in the pipeline, errors that do not stop a script, modules, and commands on other computers."
---
# PowerShell — How It Works

<div class="kb-summary">
How PowerShell works: the two versions, objects in the pipeline, errors that do not stop a script, modules, and commands on other computers.

*Applies to: PowerShell 7.6 (LTS) and Windows PowerShell 5.1*
</div>

## Two Different Programs

| | Windows PowerShell 5.1 | PowerShell 7 |
|---|---|---|
| Start it with | `powershell` | `pwsh` |
| Runs on | Windows, already installed | Windows, Linux, macOS. You install it |
| New features | No | Yes |
| `$PSVersionTable.PSEdition` | `Desktop` | `Core` |

Both can be on the same computer. **Use 7 for new scripts**, unless a module only works in 5.1. Version 7.6 is supported until November 2028. Versions 7.4 and 7.5 ended in November 2026.

Some old commands are gone in 7, such as `Get-WmiObject` (use `Get-CimInstance`) and `Get-EventLog` (use `Get-WinEvent`).

Sources: [support dates](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle), [differences](https://learn.microsoft.com/en-us/powershell/scripting/whats-new/differences-from-windows-powershell).

## Objects, Not Text

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
g: "Get-Service\ngives objects"
w: "Where-Object\nkeeps the stopped ones"
s: "Select-Object\nkeeps name and status"
p: "Screen: only now\nit becomes text"
g -> w
w -> s
s -> p
```

```powershell
Get-Service | Where-Object Status -eq 'Stopped' | Select-Object Name, Status
```

Each command passes on real objects with properties. So you don't have to cut text into pieces. To see what an object has, add `| Get-Member`.

**Put `Format-Table` only at the very end.** After it, the objects are only good for the screen, and `Export-Csv` writes nonsense.

## Errors Often Don't Stop a Script

This surprises most people. Many errors are only shown, and **the script goes on with the next line**. `try`/`catch` doesn't notice them either.

Put this at the top of scripts that change something:

```powershell
$ErrorActionPreference = 'Stop'

try {
    Copy-Item -Path 'C:\Data\report.csv' -Destination 'D:\Archive'
    Remove-Item -Path 'C:\Data\report.csv'
}
catch {
    Write-Error "Stopped: $_"
    exit 1
}
```

Without the first line, a failed copy would be followed by the delete.

Programs such as `robocopy` or `git` are different. Check `$LASTEXITCODE` after them. Source: [errors](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_error_handling).

## Modules

A module is a folder with commands. PowerShell loads it when you first use one of them. It looks in the folders of `$env:PSModulePath`.

```text
MyModule/
  MyModule.psd1     name, version, what it offers
  MyModule.psm1     loads the files below
  Public/           commands for users
  Private/          helpers
```

PowerShell 5.1 and 7 have **different module folders**. That's why a module can be there in one and missing in the other.

```powershell
Get-Module -ListAvailable | Select-Object Name, Version, Path
```

## Commands on Other Computers

| Way | Port |
|---|---|
| WinRM, standard on Windows | 5985 (HTTP), 5986 (HTTPS) |
| SSH, only PowerShell 7 | 22 |

```powershell
Invoke-Command -ComputerName server1, server2 -ScriptBlock { Get-Service W32Time }
```

- The commands run **there**, and the results come back as copies. You can read them, but methods such as `.Stop()` are gone.
- Your own variables aren't known there. Write `$using:name`.
- **From there to a third computer**, for example a file share, you usually get "access denied". Your login isn't passed on. This is called the *second hop*.

Source: [second hop](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/ps-remoting-second-hop).

## Several Things at Once

Only in PowerShell 7:

```powershell
$servers | ForEach-Object -Parallel {
    [pscustomobject]@{
        Server = $_
        Online = Test-Connection -TargetName $_ -Count 1 -Quiet
    }
} -ThrottleLimit 10
```

The default is 5 at a time. It helps when the script mostly **waits**, for example for servers. For short calculations it's slower.

## The Execution Policy Isn't Protection

It prevents accidents, such as a double-click on an unknown script. Anyone can get around it. Microsoft says itself that it's no security boundary. What really helps: no admin rights for daily work, logging, and App Control. See [Hardening](../../security/hardening/index.md).

Source: [execution policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies).

## Useful Built-in Variables

| Variable | Holds |
|---|---|
| `$_` | The current object |
| `$Error[0]` | The newest error |
| `$LASTEXITCODE` | Result of the last program. 0 usually means good |
| `$PSScriptRoot` | Folder of the script that's running |
| `$PSVersionTable` | Your version |

## See also

- [PowerShell — Design Standards](../design-standards/index.md)
- [PowerShell — Integrations](../integrations/index.md)
- [PowerShell — Deploy](../../deploy/index.md)
