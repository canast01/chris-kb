---
tags:
  - operations
  - powershell
description: "Check that scheduled PowerShell scripts really ran, that remoting works, and that versions, modules and certificates are still good."
---
# PowerShell — Health Checks

<div class="kb-summary">
Check that your scripts really ran, and that they can run again.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: down
a: "Did every task run?"
b: "Did it do its work?"
c: "Can it reach the servers?"
d: "Will it run next month?"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator of the automation server
- **Changes:** these checks only read
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

This assumes that your tasks are in one folder of the Task Scheduler, here `\Automation\`:

```powershell
Get-ScheduledTask -TaskPath '\Automation\' | ForEach-Object {
    $info = $_ | Get-ScheduledTaskInfo
    [pscustomobject]@{
        Task    = $_.TaskName
        State   = $_.State
        LastRun = $info.LastRunTime
        Result  = '0x{0:X}' -f $info.LastTaskResult
        NextRun = $info.NextRunTime
    }
} | Format-Table -AutoSize

$PSVersionTable.PSVersion
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, SizeRemaining, Size
```

| Check | Good | If not |
|---|---|---|
| `State` | `Ready` or `Running` | `Disabled`: who turned it off, and why? |
| `LastRun` | As recent as the schedule says | [Find out why](#a-task-didnt-run) |
| `Result` | `0x0` | See the table below |
| `NextRun` | In the future | The schedule has ended. Check the trigger |

| Result | Means |
|---|---|
| `0x0` | The program said that it worked |
| `0x1` | The script ended with an error. Read its log |
| `0x41301` | It's running now |
| `0x41303` | It has never run |
| `0x80070005` | Access denied. Check the account's rights |

`0x0` is true only if the script reports its errors. Many scripts always end with 0. See the [script template](../scripts/index.md#script-template).

## Did It Do Its Work?

- The output file is from today, and about as large as usual
- The number of items in the log makes sense
- The change is visible in the target system

A dead server can't send an alert. So let each script send a sign of life to your monitoring system after a good run. The monitoring system then raises an alert if none came.

## Can It Reach the Servers?

```powershell
$servers = Get-Content -Path .\servers.txt
Invoke-Command -ComputerName $servers -ScriptBlock { $PSVersionTable.PSVersion.ToString() } `
    -ErrorAction SilentlyContinue -ErrorVariable failed |
    Select-Object PSComputerName, @{ Name = 'Version'; Expression = { $_ } }
$failed | ForEach-Object { $_.TargetObject }
```

The last line shows the servers that didn't answer. Run it with the **task's** account to test its rights too.

## Will It Run Next Month?

**Is PowerShell still supported?** 7.6 gets fixes until November 2028. Versions 7.4 and 7.5 ended in November 2026. See the [list](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle).

**Which modules have a newer version?**

```powershell
Get-PSResource -Scope AllUsers | Group-Object Name | ForEach-Object {
    $have = $_.Group | Sort-Object Version -Descending | Select-Object -First 1
    $new = Find-PSResource -Name $have.Name -ErrorAction SilentlyContinue
    if ($new -and $new.Version -gt $have.Version) {
        [pscustomobject]@{ Name = $have.Name; Have = $have.Version; New = $new.Version }
    }
}
```

**When do certificates end?**

```powershell
Get-ChildItem -Path Cert:\LocalMachine\My | Where-Object NotAfter -lt (Get-Date).AddDays(30) |
    Select-Object Subject, NotAfter, Thumbprint
```

**When do passwords and tokens end?** Look in the target systems, and put the dates in a calendar.

## A Task Didn't Run

1. Look at the history of the task in Task Scheduler. If it's empty, it's turned off: **Enable All Tasks History**.
2. Read the script's own log or transcript.
3. Run the task from the Task Scheduler, and not the script by hand. Your own account has other rights:

    ```powershell
    Start-ScheduledTask -TaskPath '\Automation\' -TaskName '<task>'
    ```

    First check that it's safe to run it now, and to run it twice.

4. Look up the message in [Common issues](../../troubleshooting/common-issues/index.md).

## Verify

- Every task ran on time, and you looked at one result yourself
- You know who gets the alert when one fails

## See also

- [Procedures](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
