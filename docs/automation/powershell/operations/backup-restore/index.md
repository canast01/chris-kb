---
tags:
  - operations
  - powershell
description: "What to keep so that you can rebuild a PowerShell automation server: scripts, modules, scheduled tasks and secrets, with restore steps."
---
# PowerShell — Backup & Restore

<div class="kb-summary">
Keep what you need to rebuild your automation, and practise the restore.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
g: "Git: scripts"
m: "Saved modules"
t: "Exported tasks"
s: "Secrets manager"
r: "New server"
g -> r
m -> r
t -> r
s -> r
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator of the automation server, and the Git repository
- **Changes:** the backup only reads. Before a restore, stop the tasks on the old server, or both will do the same work
- **Names:** replace anything in `<angle_brackets>` with your own value

## What to Keep

| What | Where |
|---|---|
| Scripts, your own modules and profiles | Git |
| Names and versions of the modules you use | Git, in a file |
| Scheduled tasks | Exported, in Git |
| Passwords and tokens | A secrets manager |
| Output and state files | Your normal backup |

!!! warning "Files from `Export-Clixml` don't survive a move"
    On Windows, only the **same user on the same computer** can read a password saved this way. On a new server you need the password itself. So keep it in your secrets manager too.

## Make the Backup

1. Save the list of modules:

    ```powershell
    Get-PSResource -Scope AllUsers | Select-Object Name, Version, Repository |
        Export-Csv -Path .\modules.csv -NoTypeInformation
    ```

2. If the new server can't reach the internet, save the modules too:

    ```powershell
    Save-PSResource -Name <module> -Version <version> -Path <folder>
    ```

3. Export your tasks. This takes one folder of the Task Scheduler:

    ```powershell
    Get-ScheduledTask -TaskPath '\Automation\' | ForEach-Object {
        Export-ScheduledTask -TaskName $_.TaskName -TaskPath $_.TaskPath |
            Set-Content -Path ".\tasks\$($_.TaskName).xml"
    }
    ```

    The files hold the name of the account, but not its password. Check that no script argument holds a secret.

4. Commit the files.

## Restore

1. **Turn off the tasks on the old server,** if it still runs.
2. Install the same PowerShell version, and the modules with the versions from `modules.csv`.
3. Get the scripts from Git, and set the rights on the folder. Only administrators may change it.
4. Add the secrets again, **as the account that runs the tasks**.
5. Bring back the state files.
6. Run each script by hand, in its test mode if it has one.
7. Add the tasks:

    ```powershell
    $xml = Get-Content -Path '.\tasks\<task>.xml' -Raw
    Register-ScheduledTask -TaskName '<task>' -TaskPath '\Automation\' -Xml $xml
    ```

    - For a [managed account](../procedures/index.md#run-a-script-on-a-schedule), first allow the new server to use it in Active Directory
    - For a normal account, Windows needs its password. Add the task in the Task Scheduler with **Import Task**, which asks for it

## Verify

- Each task ran on its own schedule, and its result is right
- The old server doesn't run them any more
- You practise this once a year

## See also

- [Procedures](../procedures/index.md)
- [Authentication](../../security/authentication/index.md)
- [Health checks](../health-checks/index.md)
