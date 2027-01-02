---
tags:
  - powershell
  - troubleshooting
description: "A PowerShell script fails? Read the whole error, compare the environment, find the line, and test the connection to the other server."
---
# PowerShell — Diagnostics

<div class="kb-summary">
A script fails? Four steps, from the error to the line that causes it.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Read the\nwhole error"
b: "2. Compare the\nenvironment"
c: "3. Find the line"
d: "4. Test the\nconnection"
a -> b -> c -> d
```
## Before you begin

- **Access:** the **same account** and the same computer as the script that fails
- **Ask:** did it ever work? What was changed? A module, an update, a password?
- **Does the script change things?** Then don't just run it again. Use a test system, or `-WhatIf` if it has that

## 1. Read the Whole Error

```powershell
# PowerShell 7
Get-Error
# Windows PowerShell 5.1
$Error[0] | Format-List * -Force
$Error[0].Exception.InnerException
# Which lines led there
$Error[0].ScriptStackTrace
```

**No error, but the result is wrong?** Many errors don't stop a script. For a test, put this at the top:

```powershell
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
```

## 2. Compare the Environment

It works for you, but not as a scheduled task? Compare these in both places:

```powershell
$PSVersionTable
whoami
Get-Location
Get-ExecutionPolicy -List
Get-Module -ListAvailable <module> | Select-Object Name, Version, Path
```

- **Another version:** `powershell.exe` is 5.1, `pwsh.exe` is 7. They don't share all modules
- **Scheduled tasks** have no network drives such as `X:`. Use `\\server\share`
- **The file was downloaded:** read it first. Then `Unblock-File <script>`

## 3. Find the Line

```powershell
# Stop at a line, and look around. F10 or "s" goes on, "q" stops
Set-PSBreakpoint -Script .\script.ps1 -Line 42
.\script.ps1
Get-PSBreakpoint | Remove-PSBreakpoint
```

In VS Code it's easier: click next to the line number, and press F5.

??? info "A command takes the wrong values, or is not found"

    ```powershell
    Trace-Command -Name ParameterBinding -PSHost -Expression { <command> }
    Trace-Command -Name CommandDiscovery -PSHost -Expression { <command> }
    ```

    `Trace-Command` **really runs** the command.
??? info "Record everything"

    ```powershell
    Start-Transcript -Path C:\temp\run.txt
    .\script.ps1
    Stop-Transcript
    ```

    **The file shows everything on the screen, passwords too.** Save it where only you can read it, and delete it afterwards.

## 4. Test the Connection

```powershell
Test-NetConnection <server> -Port 5985      # 5986 with HTTPS
Test-WSMan -ComputerName <server>
# The real test: with your account
Invoke-Command -ComputerName <server> { hostname }
```

| Result | Means |
|---|---|
| The port is closed | firewall, or the service WinRM doesn't run there |
| `Test-WSMan` works, `Invoke-Command` doesn't | the network is fine. Your account has no rights |
| `Access is denied` only from there to a **third** server | [the second hop](../../security/authentication/index.md#the-second-hop) |
| Certificate error | the name or the CA is wrong. Repair it, don't switch off the check |

## Verify resolution

- The script runs to the end, **started the same way as normally**
- The result is right, not only without an error
- Breakpoints and transcripts are removed

Source: [Microsoft, Get-Error](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-error).

## See also

- [PowerShell — Common Issues](../common-issues/index.md)
- [PowerShell — Escalation](../escalation/index.md)
