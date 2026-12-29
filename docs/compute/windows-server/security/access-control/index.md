---
tags:
  - windows
  - security
description: "Control who can do what on Windows Server: local administrators, Windows LAPS, folder permissions, limited admin sessions with JEA, and access reviews."
---
# Windows Server — Access Control

<div class="kb-summary">
Give people only the access they need, and check it often.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
p: "Person"
g: "Domain group"
a: "Local Administrators"
j: "JEA: a few commands"
f: "Folder permissions"
p -> g: "is a member"
g -> a: "server admins only"
g -> j: "helpers"
g -> f: "users"
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator, and rights to change the Group Policy for these servers
- **Changes:** keep one working administrator session open while you change access, so you can undo a mistake
- **Names:** replace anything in `<angle brackets>` with your own value

## Main Rules

- Give access to **groups**, never to single people
- Use a separate account for admin work
- Don't log in to servers with Domain Admin accounts. Someone who controls the server can steal them
- Remove access when a job changes, not only when someone leaves

## Local Administrators

See who is in the group:

```powershell
Get-LocalGroupMember -Group Administrators
```

Control it with Group Policy, so every server has the same list: **Computer Configuration > Preferences > Control Panel Settings > Local Users and Groups**.

!!! warning "Restricted Groups replaces the whole list"
    The older **Restricted Groups** policy, used with its **Members** list, removes everyone who isn't on that list. Test it on one server first.

## Local Administrator Passwords

If every server has the same local password, one stolen password opens them all. **Windows LAPS** gives each server a different one, changes it by itself and stores it in Active Directory or Microsoft Entra ID.

It's built in to Windows Server 2025, and to 2019 and 2022 with the April 2023 update or later. For Active Directory:

1. Add the LAPS fields to the schema. You do this once for the whole forest, as a Schema Admin:

    ```powershell
    Update-LapsADSchema
    ```

2. Let the servers save their own passwords:

    ```powershell
    Set-LapsADComputerSelfPermission -Identity "<servers-ou>"
    ```

3. Choose who may read them:

    ```powershell
    Set-LapsADReadPasswordPermission -Identity "<servers-ou>" -AllowedPrincipals "<domain>\<group>"
    ```

4. Turn it on in Group Policy, under **Administrative Templates > System > LAPS**.
5. On one server, apply it now, then read the password:

    ```powershell
    Invoke-LapsPolicyProcessing
    Get-LapsADPassword -Identity <server> -AsPlainText
    ```

Event 10018 in the LAPS log means that the password was saved in Active Directory.

The old separate product, Microsoft LAPS, is deprecated. Don't install it on new servers.

## Folder Permissions

Look before you change anything, and save a copy:

```cmd
icacls <drive>:\<folder>
icacls <drive>:\<folder> /save C:\Temp\acl.txt /t /c
```

Give a group access to a folder and everything in it:

```cmd
icacls <drive>:\<folder> /grant "<domain>\<group>:(OI)(CI)M"
```

`M` means modify, and `RX` means read and run. Full control (`F`) also lets people change the permissions, so users rarely need it.

If a folder must stop taking permissions from its parent, use `/inheritance:d`. It copies the current ones first. `/inheritance:r` removes them, and can lock everyone out.

## Give Limited Admin Rights with JEA

Just Enough Administration (JEA) lets someone run a few admin commands without being an administrator. This example lets helpers restart only the print service.

1. Make a module folder for the role:

    ```powershell
    $m = 'C:\Program Files\WindowsPowerShell\Modules\PrintHelp'
    New-Item -ItemType Directory "$m\RoleCapabilities"
    New-ModuleManifest "$m\PrintHelp.psd1"
    ```

2. List what the role may do:

    ```powershell
    $commands = @(
        @{ Name = 'Restart-Service'; Parameters = @{ Name = 'Name'; ValidateSet = 'Spooler' } }
        @{ Name = 'Get-Service';     Parameters = @{ Name = 'Name'; ValidateSet = 'Spooler' } }
    )
    New-PSRoleCapabilityFile "$m\RoleCapabilities\PrintHelp.psrc" -VisibleCmdlets $commands
    ```

3. Say who gets the role:

    ```powershell
    New-Item -ItemType Directory 'C:\JEA\Transcripts'
    New-PSSessionConfigurationFile 'C:\JEA\PrintHelp.pssc' -SessionType RestrictedRemoteServer -RunAsVirtualAccount -TranscriptDirectory 'C:\JEA\Transcripts' -RoleDefinitions @{ '<domain>\<group>' = @{ RoleCapabilities = 'PrintHelp' } }
    Test-PSSessionConfigurationFile 'C:\JEA\PrintHelp.pssc'
    ```

4. Turn it on. This restarts WinRM and ends every remote PowerShell session:

    ```powershell
    Register-PSSessionConfiguration -Name PrintHelp -Path 'C:\JEA\PrintHelp.pssc' -Force
    ```

5. See exactly what one person can do:

    ```powershell
    Get-PSSessionCapability -ConfigurationName PrintHelp -Username '<domain>\<user>'
    ```

Never allow `Start-Process`, `New-Service`, `Add-LocalGroupMember`, `net.exe` or anything with a wildcard. Each can give full control. Only administrators should be able to change the module folder.

## Who Can Log In

These settings are in Group Policy, under **Windows Settings > Security Settings > Local Policies > User Rights Assignment**:

| Setting | Use it to |
|---|---|
| Allow log on through Remote Desktop Services | List the groups that may use Remote Desktop |
| Deny log on through Remote Desktop Services | Keep service accounts out |
| Deny log on locally | Keep Domain Admins off member servers |

A deny always wins. Check that you aren't in a denied group.

## Review Access

Every few months:

1. List the administrators of every server with the [script](../../operations/scripts/index.md#who-is-a-local-administrator).
2. Ask the owner of each group who still needs it.
3. Remove the rest, and note who agreed.

## See also

- [Windows Server — Authentication](../authentication/index.md)
- [Windows Server — Hardening](../hardening/index.md)
- [Active Directory — Access Control](../../active-directory/security/access-control.md)
- [JEA overview (microsoft.com)](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/jea/overview)
