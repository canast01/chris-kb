---
tags:
  - operations
  - powershell
description: "Choose a PowerShell version, update it on Windows and Linux, move scripts from 5.1 to 7, and update modules without breaking your scripts."
---
# PowerShell — Install & Upgrade

<div class="kb-summary">
Update PowerShell and its modules without breaking your scripts.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: down
a: "Read what changed"
b: "Update a test server"
q: "Do the scripts work?" {shape: diamond}
c: "Update production"
d: "Fix the scripts"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
d -> q
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator account, and a list of the scripts on the server
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Which Version?

| Version | Kind | Fixes until |
|---|---|---|
| 7.7 | Newest | See the [list](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle). It has no MSI package |
| 7.6 | Long-term support | November 2028 |
| 7.4 and 7.5 | | **Ended in November 2026** |
| 5.1 | Part of Windows | As long as your Windows version |

For servers, take 7.6. If you still have 7.4 or 7.5, update now.

## Update on Windows

1. Which scripts and tasks use PowerShell 7?

    ```powershell
    Get-ScheduledTask | Where-Object { $_.Actions.Execute -match 'pwsh' } | Select-Object TaskPath, TaskName
    ```

2. Wait until no task is running, and close all `pwsh` windows.
3. Download the MSI from [GitHub](https://github.com/PowerShell/PowerShell/releases), and check its signature:

    ```powershell
    Get-AuthenticodeSignature -FilePath .\PowerShell-<version>-win-x64.msi | Format-List Status, SignerCertificate
    ```

    It must say `Valid`, and the signer must be Microsoft Corporation.

4. Install it:

    ```powershell
    msiexec.exe /package .\PowerShell-<version>-win-x64.msi /quiet /norestart /log install.log ADD_PATH=1
    ```

    It replaces the older 7.x version. Version 5.1 stays.

By default, the MSI also lets Microsoft Update install new versions. That's good for fixes. If you want to choose the time yourself, control it with your update tool, such as WSUS.

## Update on Linux

```bash
apt install --only-upgrade powershell    # Ubuntu
dnf upgrade powershell                   # RHEL
```

This can also take you to the next major version. Check the version that it offers before you say yes.

## Move a Script from 5.1 to 7

| Different in 7 | Do this |
|---|---|
| Text files are UTF-8 without a mark at the start | Set `-Encoding` if another program reads the file |
| `Get-WmiObject` isn't there | Use `Get-CimInstance` |
| `Get-EventLog` isn't there | Use `Get-WinEvent` |
| Some Windows modules don't load | Try `Import-Module <name> -UseWindowsPowerShell` |
| `powershell.exe` starts 5.1 | Write `pwsh.exe` in the task |

Microsoft has the [full list](https://learn.microsoft.com/en-us/powershell/scripting/whats-new/differences-from-windows-powershell).

To test, run the same script in both, and compare the output. Do it with a script that only reads, or on a test system.

If the script works well in 5.1 and nobody changes it, you can leave it there.

## Update Modules

1. Look at the new version, and read its release notes:

    ```powershell
    Find-PSResource -Name <module>
    ```

2. Install it next to the old one, on a test server:

    ```powershell
    Install-PSResource -Name <module> -Version <new_version> -Scope AllUsers
    ```

3. Open a new window, and test your scripts.
4. Do the same in production. Keep the old version for a few weeks.

PowerShell loads the newest version by itself. To stay on one version, write it at the top of the script:

```powershell
#Requires -Modules @{ ModuleName = '<module>'; RequiredVersion = '<version>' }
```

**To go back,** remove the new one: `Uninstall-PSResource -Name <module> -Version <new_version>`.

Don't update all modules at once. If something breaks, you won't know which one did it.

## Verify

```powershell
$PSVersionTable
Get-Module -ListAvailable -Name <module> | Select-Object Name, Version
```

- The version is right, also in a new window
- Remoting still works
- Every task has run at least once with the new version, and its result is right

## See also

- [Environment setup](../../deploy/index.md)
- [Health checks](../health-checks/index.md)
- [Known issues](../../troubleshooting/known-issues.md)
