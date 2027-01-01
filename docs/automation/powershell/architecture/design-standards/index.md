---
tags:
  - architecture
  - powershell
description: "PowerShell script standards: names, parameters, errors, logs, help text and tests."
---
# PowerShell — Design Standards

<div class="kb-summary">
Rules for PowerShell scripts that others can read, test and run safely.

*Applies to: PowerShell 7.4 and later. Windows PowerShell 5.1 where it says so*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

a: "Check the input"
b: "Show what would happen\n(-WhatIf)"
c: "Do it, one object at a time"
d: "Stop at the first error"
e: "Write a log and an exit code"
a -> b -> c -> d -> e
```

The [script template](../../operations/scripts/index.md#script-template) already does all this. Start from it.

## Names

| Thing | Rule | Example |
|---|---|---|
| Function | Verb and singular noun. Take the verb from `Get-Verb` | `Get-ServerReport` |
| Your own functions | Add a short prefix, so names don't clash | `Get-KbServerReport` |
| Parameter | Whole words, like the built-in commands | `-ComputerName` |
| Script file | The same as the function | `Get-ServerReport.ps1` |

In scripts, write commands in full: `Where-Object`, not `?`. Short forms are for typing.

## Parameters

- Give each one a type
- Use `[Parameter(Mandatory)]` if there's no safe default
- Let PowerShell check the values: `[ValidateSet('Test', 'Prod')]` or `[ValidateRange(1, 50)]`
- Take a login as `[pscredential]`, never as text. See [Passwords for scripts](../../security/authentication/index.md#passwords-for-scripts)

## Scripts That Change Something

Use `SupportsShouldProcess`, and put **every** change behind `ShouldProcess`. Otherwise `-WhatIf` looks safe, but isn't.

```powershell
function Remove-KbOldLog {
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory)] [string] $Path,
        [ValidateRange(1, 3650)] [int] $Days = 30
    )

    $limit = (Get-Date).AddDays(-$Days)
    Get-ChildItem -LiteralPath $Path -Filter '*.log' -File -ErrorAction Stop |
        Where-Object { $_.LastWriteTime -lt $limit } |
        ForEach-Object {
            if ($PSCmdlet.ShouldProcess($_.FullName, 'Delete')) {
                Remove-Item -LiteralPath $_.FullName -ErrorAction Stop
            }
        }
}
```

Try it with `Remove-KbOldLog -Path C:\Logs -WhatIf`.

## Errors

- Put `$ErrorActionPreference = 'Stop'` at the top of a script. Without it, many errors only show a red text, and the script goes on
- `try` and `catch` only work for errors that stop
- Only catch an error if you can do something about it. An empty `catch` hides faults
- Programs such as `robocopy.exe` don't raise errors here. Check `$LASTEXITCODE`
- End with `exit 1` if something failed, so that the Task Scheduler sees it

## Output

- Return **objects**, not finished text. Then others can sort, filter and save them
- Don't use `Format-Table` inside a function. It breaks the next step
- `Write-Verbose` is for details, `Write-Warning` for things to look at
- Never write passwords or tokens to the screen or a log

## Help Text

Put this at the top of each function. `Get-Help` shows it:

```powershell
<#
.SYNOPSIS
    Deletes old log files.
.PARAMETER Path
    The folder with the logs.
.PARAMETER Days
    Files older than this are deleted. Default: 30.
.EXAMPLE
    Remove-KbOldLog -Path C:\Logs -Days 14 -WhatIf
#>
```

## Tests

Two free tools help. Install them with `Install-PSResource PSScriptAnalyzer, Pester`.

| Tool | What it does |
|---|---|
| [PSScriptAnalyzer](https://learn.microsoft.com/powershell/utility-modules/psscriptanalyzer/overview) | Finds common mistakes: `Invoke-ScriptAnalyzer -Path . -Recurse` |
| [Pester](https://pester.dev/) | Runs your tests: `Invoke-Pester -Path ./tests` |

```powershell
Describe 'Remove-KbOldLog' {
    BeforeAll { . $PSScriptRoot/../Remove-KbOldLog.ps1 }

    BeforeEach {
        $old = New-Item -Path TestDrive:/old.log -ItemType File -Force
        $old.LastWriteTime = (Get-Date).AddDays(-60)
        New-Item -Path TestDrive:/new.log -ItemType File -Force
    }

    It 'deletes only the old file' {
        Remove-KbOldLog -Path TestDrive:/ -Days 30
        'TestDrive:/old.log' | Should -Not -Exist
        'TestDrive:/new.log' | Should -Exist
    }

    It 'deletes nothing with -WhatIf' {
        Remove-KbOldLog -Path TestDrive:/ -Days 30 -WhatIf
        'TestDrive:/old.log' | Should -Exist
    }
}
```

`TestDrive:` is a folder that Pester makes for the test and deletes afterwards.

## See also

- [Script template](../../operations/scripts/index.md#script-template)
- [Procedures](../../operations/procedures/index.md)
- [Microsoft: approved verbs](https://learn.microsoft.com/powershell/scripting/developer/cmdlet/approved-verbs-for-windows-powershell-commands)
