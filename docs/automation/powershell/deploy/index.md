---
tags:
  - deployment
  - powershell
search:
  boost: 1.5
description: "Set up PowerShell for automation on Windows and Linux: install it, add modules, allow your scripts, connect to servers, and keep a log."
---
# PowerShell — Environment Setup

<div class="kb-summary">
Set up PowerShell for automation, on your computer and on a server.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
a: "Install\nPowerShell 7"
b: "Add modules"
c: "Allow your\nscripts"
d: "Connect to\nservers"
e: "Keep a log"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator account for the installation. Modules can go into your own account
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Two Kinds of PowerShell

| | Windows PowerShell 5.1 | PowerShell 7 |
|---|---|---|
| Command | `powershell.exe` | `pwsh` |
| Comes with Windows | Yes | No, you install it |
| Runs on | Windows | Windows, Linux and macOS |
| New features | No | Yes |

Both can be on the same computer. They have **separate** modules, settings and logs. A script that works in one may fail in the other, so always write down which one you use.

## Install PowerShell 7

For servers, take **7.6**. It has long-term support until November 2028. Version 7.7 has no MSI package, and Microsoft recommends the MSI for servers.

=== "Windows"

    Download the 7.6 MSI from [GitHub](https://github.com/PowerShell/PowerShell/releases), or on a Windows computer:

    ```powershell
    winget install --id Microsoft.PowerShell --source winget
    ```

    `winget` installs the newest version, as an MSIX package.

=== "Ubuntu"

    Add Microsoft's repository first, with [Microsoft's Ubuntu guide](https://learn.microsoft.com/en-us/powershell/scripting/install/install-ubuntu). Then:

    ```bash
    apt install powershell
    ```

=== "RHEL"

    Add Microsoft's repository first, with [Microsoft's RHEL guide](https://learn.microsoft.com/en-us/powershell/scripting/install/install-rhel). Then:

    ```bash
    dnf install powershell
    ```

## Add Modules

```powershell
Find-PSResource -Name <module>
Install-PSResource -Name <module> -Version <version> -Scope CurrentUser
```

| Module | For |
|---|---|
| `VCF.PowerCLI` | vSphere |
| `Az` | Azure |
| `Microsoft.PowerShell.SecretManagement` | Passwords and tokens |
| `PSScriptAnalyzer` | Finds mistakes in scripts |

Anyone can publish in the PowerShell Gallery. Check the name, the author and the project page first. On servers, always give a version.

If `Install-PSResource` isn't there, you're in Windows PowerShell 5.1. Use `Install-Module` with `-RequiredVersion`.

## Allow Your Scripts

```powershell
Get-ExecutionPolicy -List
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

With `RemoteSigned`, your own scripts run. Scripts from the internet need a signature. If Group Policy sets this, your command changes nothing: ask the team that manages it.

The execution policy protects you from mistakes. It doesn't stop an attacker. See [Hardening](../security/hardening/index.md).

## Connect to Servers

Windows Server already allows this for administrators. Test it:

```powershell
Test-WSMan -ComputerName <server_name>
Invoke-Command -ComputerName <server_name> -ScriptBlock { $PSVersionTable.PSVersion }
```

- Use the server's **name**, and not its IP address. Only then does Kerberos prove that it's the right server
- This normally answers from version 5.1, also when you use 7 yourself. For 7 on the other side, install it there, run `Enable-PSRemoting` in it, and add `-ConfigurationName PowerShell.7`

For servers outside your domain, use [HTTPS](../operations/procedures/index.md#remoting-over-https). Don't just add them to `TrustedHosts`: that only turns off the check of who answers.

## Keep a Log

In each script that changes something:

```powershell
Start-Transcript -Path "<folder>\$(Get-Date -Format yyyyMMdd-HHmmss).log"
try {
    # your work
}
finally {
    Stop-Transcript
}
```

A transcript can hold passwords that appear on the screen. Let only a few people read the folder. To log everything on a server, see [Hardening](../security/hardening/index.md#log-what-runs).

## Keep Your Scripts in Git

Put them in a repository, and let a second person check each change. Test them there with `PSScriptAnalyzer`:

```powershell
Invoke-ScriptAnalyzer -Path . -Recurse
```

## Verify

```powershell
$PSVersionTable
Get-PSResource -Scope CurrentUser
Get-ExecutionPolicy -List
Invoke-Command -ComputerName <server_name> -ScriptBlock { hostname }
```

- The version is the one you want
- Your modules are there, with the right versions
- The last command shows the name of the other server

## See also

- [Procedures](../operations/procedures/index.md)
- [CLI reference](../operations/cli-reference/index.md)
- [Common issues](../troubleshooting/common-issues/index.md)
