---
tags:
  - powershell
  - security
description: "Decide who may use PowerShell remoting and which commands they can run, with Just Enough Administration, and protect the script folders."
---
# PowerShell — Access Control

<div class="kb-summary">
Decide who can connect with PowerShell, and what they can do there.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
u: "Helpdesk user"
e: "JEA endpoint"
c: "Two allowed\ncommands"
x: "Everything else"
u -> e
e -> c: "Yes"
e -> x: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator of the server
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production. Registering an endpoint restarts WinRM and ends all remote sessions
- **Names:** replace anything in `<angle_brackets>` with your own value

## Who Can Connect?

| Group on the server | Can connect | Rights there |
|---|---|---|
| Administrators | Yes | Everything |
| Remote Management Users | Yes | Only what the account can do anyway |
| Everyone else | No | |

```powershell
Get-LocalGroupMember -Group 'Administrators'
Get-LocalGroupMember -Group 'Remote Management Users'
Get-PSSessionConfiguration | Format-Table Name, Permission -Wrap
```

Check these lists regularly. Limit in the firewall which networks can reach ports 5985 and 5986.

## Give Only a Few Commands

**Just Enough Administration** (JEA) lets people run a few commands with administrator rights, without being administrators.

This example lets the helpdesk look at services, and restart only the print spooler. Do it in **Windows PowerShell 5.1**, as an administrator.

1. Create a module with a role:

    ```powershell
    $module = 'C:\Program Files\WindowsPowerShell\Modules\HelpdeskRole'
    New-Item -Path "$module\RoleCapabilities" -ItemType Directory
    New-ModuleManifest -Path "$module\HelpdeskRole.psd1"
    $commands = @(
        'Get-Service'
        @{ Name = 'Restart-Service'; Parameters = @{ Name = 'Name'; ValidateSet = 'Spooler' } }
    )
    New-PSRoleCapabilityFile -Path "$module\RoleCapabilities\Helpdesk.psrc" -VisibleCmdlets $commands
    ```

2. Say who gets this role:

    ```powershell
    $settings = @{
        Path                = 'C:\ProgramData\JEA\Helpdesk.pssc'
        SessionType         = 'RestrictedRemoteServer'
        RunAsVirtualAccount = $true
        TranscriptDirectory = 'C:\ProgramData\JEA\Transcripts'
        RoleDefinitions     = @{ '<DOMAIN>\<helpdesk_group>' = @{ RoleCapabilities = 'Helpdesk' } }
    }
    New-Item -Path 'C:\ProgramData\JEA\Transcripts' -ItemType Directory -Force
    New-PSSessionConfigurationFile @settings
    Test-PSSessionConfigurationFile -Path $settings.Path
    ```

    The test must say `True`. Normal users must not be able to read or change these folders.

3. Register it. **This ends all remote sessions on the server:**

    ```powershell
    Register-PSSessionConfiguration -Name 'Helpdesk' -Path 'C:\ProgramData\JEA\Helpdesk.pssc' -Force
    ```

4. Test it as a helpdesk user:

    ```powershell
    Enter-PSSession -ComputerName <server> -ConfigurationName Helpdesk
    Get-Command
    ```

    You see your two commands, and a few basic ones.

**To remove it:** `Unregister-PSSessionConfiguration -Name 'Helpdesk'`

!!! warning "Some commands give away everything"
    Never allow these in a role: `Start-Process`, `Invoke-Expression`, `Invoke-Command`, `New-Service`, `Register-ScheduledTask`, `Add-LocalGroupMember`, or a `*`. With them, a user can make themselves an administrator.

    On a **domain controller**, the virtual account is a **Domain Admin**. Be extra careful there.

JEA works only through WinRM. It doesn't work through SSH.

## Protect the Script Folders

Anyone who can change a scheduled script has the rights of its account.

| What | Who can change it |
|---|---|
| The scripts, and their folder | Administrators only |
| Module folders in `C:\Program Files` | Administrators only |
| The profile for all users: `$PROFILE.AllUsersAllHosts` | Administrators only |
| The log folder | The script's account. It should only be able to add files |

## Accounts for Scripts

- One [managed account](../../operations/procedures/index.md#run-a-script-on-a-schedule) per job, with only the rights for this job
- Not an administrator, and never a Domain Admin
- No personal accounts. The job stops when the person leaves

## Verify

- A normal user can't connect, and can't change a script
- A helpdesk user can't run a command that isn't on the list
- There's a transcript for each JEA session

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Microsoft: JEA](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/jea/overview)
