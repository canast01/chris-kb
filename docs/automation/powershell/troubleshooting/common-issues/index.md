---
tags:
  - troubleshooting
  - powershell
search:
  boost: 1.5
description: "Fix common PowerShell problems: scripts that do not run, remoting errors, missing modules, tasks that fail, and wrong results without an error."
---
# PowerShell — Common Issues

<div class="kb-summary">
Find your problem, see the cause, and fix it.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: down
q1: "Does it run by hand?" {shape: diamond}
q2: "Does it run as a task?" {shape: diamond}
a: "Read the error text"
b: "Check account, path\nand version"
c: "Check the result"
q1 -> a: "No"
q1 -> q2: "Yes"
q2 -> b: "No"
q2 -> c: "Yes"
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** your own account for looking. Some fixes need an administrator
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle_brackets>` with your own value

## Look at This First

```powershell
$PSVersionTable
Get-Error -Newest 1
Get-ExecutionPolicy -List
```

- Are you in version 5.1 or 7? This explains many problems
- `Get-Error` shows the whole error. It needs version 7. In 5.1, use `$Error[0] | Format-List * -Force`

## A Script Doesn't Start

| Message | Cause | Fix |
|---|---|---|
| `running scripts is disabled on this system` | The execution policy | `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `is not digitally signed` | The file came from the internet, or every script needs a signature | Read the script. If it's good: `Unblock-File -Path <script>`. If the policy is `AllSigned`, [sign it](../../operations/procedures/index.md#sign-a-script) |
| `is not recognized as a name of a cmdlet` | Spelling, a missing module, or no path | For a script in this folder, write `.\script.ps1` |
| `cannot be run because it contained a "#requires" statement` | Wrong version, or a missing module | Install what the message names |

If the policy comes from Group Policy, your own setting changes nothing.

## A Module Is Missing

```powershell
Get-Module -ListAvailable -Name <module>
$env:PSModulePath -split [IO.Path]::PathSeparator
```

- **It works in one version only:** 5.1 and 7 have separate folders. Install it in the version you use
- **It works for you, but not in the task:** you installed it with `-Scope CurrentUser`. Install it with `-Scope AllUsers`
- **The wrong version loads:** `Import-Module <module> -RequiredVersion <version>`
- **A command from another module has the same name:** write the module name too, for example `Hyper-V\Get-VM`

## You Can't Connect to a Server

Go from bottom to top:

```powershell
Resolve-DnsName <server>
Test-NetConnection -ComputerName <server> -Port 5985
Test-WSMan -ComputerName <server>
Invoke-Command -ComputerName <server> -ScriptBlock { whoami }
```

| Which one fails? | Look at |
|---|---|
| The first | The name, and DNS |
| The second | The firewall, or the WinRM service on the server |
| The third | On the server, run `Enable-PSRemoting` as an administrator |
| The fourth | The login or the rights. See below |

**`Access is denied`:** your account isn't an administrator there, and isn't in *Remote Management Users*. Ask for the smallest right that you need.

**The message mentions `TrustedHosts` or HTTPS:** you used an IP address, or the server isn't in your domain. Use its name first. If it's outside the domain, set up [HTTPS](../../operations/procedures/index.md#remoting-over-https).

**It works, but a file share gives `Access is denied`:** that's the [second hop](../../security/authentication/index.md#the-second-hop).

## A Task Fails, but the Script Works by Hand

| Cause | Check |
|---|---|
| Another account | It needs its own rights, and *Log on as a batch job* |
| Another version | Does the task start `pwsh.exe` or `powershell.exe`? |
| Another folder | Use full paths, or `$PSScriptRoot` |
| A mapped drive | Use `\\server\share` |
| It waits for an answer | Add `-NonInteractive`. Then it fails with an error, and doesn't wait forever |
| It needs your profile | Put what it needs in the script |

Result codes are in [Health checks](../../operations/health-checks/index.md#run-this-routine).

## It Runs, but the Result Is Wrong

**It went on after an error.** Most errors don't stop a script. Set `$ErrorActionPreference = 'Stop'` at the top.

**A program failed, and nobody noticed.** Check `$LASTEXITCODE` after programs such as `robocopy`.

**One item works, many don't, or the other way round.** With one result, you get an object, and not a list. Write `@(...)` around the command:

```powershell
$items = @(Get-ChildItem -Path .\in -Filter *.csv)
$items.Count
```

**A variable is empty in a remote command.** Write `$Using:name`.

**The export is full of strange text.** There's a `Format-Table` before `Export-Csv`. Use `Select-Object`.

**Letters are wrong in a file.** Version 5.1 and 7 write files differently. Set `-Encoding utf8` when you write **and** when you read.

**A comparison with `$null` is strange.** Put it on the left: `$null -eq $value`.

## It's Slow

- Let the command do the filtering: `Get-ADUser -Filter "Department -eq 'IT'"`, and not `Where-Object`
- Don't use `$list += $item` in a big loop. Write `$list = foreach (...) { ... }`
- For many servers, give `Invoke-Command` the whole list. It works on 32 at the same time
- In version 7, `ForEach-Object -Parallel` helps with slow web calls. Set `-ThrottleLimit`, so that you don't overload the other side

## Get Help

Collect:

- The version, from `$PSVersionTable`
- The full error, from `Get-Error`
- The smallest piece of code that shows the problem
- Does it fail for everyone, or only for one account or server?

Remove passwords, names and addresses first.

## See also

- [Known issues](../known-issues.md)
- [Health checks](../../operations/health-checks/index.md)
- [Microsoft: remote troubleshooting](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_remote_troubleshooting)
