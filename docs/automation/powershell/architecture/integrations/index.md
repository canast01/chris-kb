---
tags:
  - architecture
  - powershell
description: "Use PowerShell with VMware, Active Directory, disks, services, event logs and installed software. Commands that only look, and the traps."
---
# PowerShell — Integrations

<div class="kb-summary">
Look things up on Windows and VMware with PowerShell. Every command here **only shows** something.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "PowerShell"
v: "VMware: PowerCLI"
w: "Windows and\nActive Directory"
r: "Other servers"
p -> v
p -> w
w -> r: "Invoke-Command"
```
!!! tip "An error or an empty list isn't good news"
    The command may have asked the wrong server, or you may not have the rights. Test with something that you know exists.

## VMware

PowerCLI is an extra module. Installing it, and safe ways to change something: [PowerCLI](../../../../virtualization/vmware/products/powercli/index.md).

```powershell
# Asks for name and password
Connect-VIServer -Server vcenter.example.com
# Which snapshots are there, and how old?
Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeMB | Sort-Object Created
# Which datastores are nearly full?
Get-Datastore | Sort-Object FreeSpaceGB | Select-Object Name, CapacityGB, FreeSpaceGB -First 10
Disconnect-VIServer -Confirm:$false
```

- **A snapshot isn't a backup.** It grows, and slows the VM down
- **Going back to a snapshot** throws away everything since then
- **Deleting an old one** needs free space and takes time. Ask the owner and the backup team, and do [one at a time](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot)

## Active Directory

Needs the RSAT tools on your computer.

```powershell
Import-Module ActiveDirectory
Get-ADUser -Identity '<username>' -Properties LastLogonDate, LockedOut, Enabled
# Accounts that nobody used for 90 days
Search-ADAccount -AccountInactive -TimeSpan 90.00:00:00 -UsersOnly |
    Select-Object SamAccountName, LastLogonDate, Enabled
# Who is a domain admin, also through other groups?
Get-ADGroupMember -Identity 'Domain Admins' -Recursive | Select-Object Name, objectClass
```

`LastLogonDate` can be **up to two weeks old**. So don't delete an account only because of it.

??? info "Did you use the old account commands from this page?"

    They set a **password that was printed on this page** for `jdoe` and `jdoe2`, and made `jdoe` a **domain administrator**.

    Did somebody run them with a real name? Tell the security team straight away. They should check the members of *Domain Admins*, and change those passwords.

## Disks

```powershell
Get-Disk | Select-Object Number, FriendlyName, SerialNumber, Size, PartitionStyle, OperationalStatus
Get-Volume | Select-Object DriveLetter, FileSystemLabel, FileSystem, Size, SizeRemaining, HealthStatus
```

**Before you format a disk:** compare the **serial number** with the storage team. Disk 1 on one server can be another disk on the next, and the number can change after a restart.

## Services

```powershell
# Should run, but doesn't
Get-Service | Where-Object { $_.StartType -eq 'Automatic' -and $_.Status -ne 'Running' } |
    Select-Object Name, DisplayName, Status
```

Some stop by themselves when their work is done. So find out **why**, before you start one.

## Event Logs

```powershell
# Errors of the last 24 hours. Level 1 = critical, 2 = error, 3 = warning
Get-WinEvent -FilterHashtable @{ LogName = 'System'; Level = 1, 2; StartTime = (Get-Date).AddDays(-1) } |
    Select-Object TimeCreated, Id, ProviderName, Message
# Programs that crashed
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Id = 1000 } -MaxEvents 20
```

- *No events were found* is shown as an **error**. Here it's good news
- `Get-EventLog` from old scripts is gone in PowerShell 7

## Installed Software

!!! danger "Don't use `Win32_Product`"
    Older versions of this page did. It doesn't only look: Windows then **checks every installed program, and may repair it**. That's slow, and can change settings on a live server. See [Microsoft's page](https://learn.microsoft.com/en-us/troubleshoot/windows-server/admin-development/windows-installer-reconfigured-all-applications).

This reads the same list from the registry:

```powershell
$keys = 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'
Get-ItemProperty -Path $keys -ErrorAction SilentlyContinue |
    Where-Object DisplayName |
    Select-Object DisplayName, DisplayVersion, Publisher | Sort-Object DisplayName
```

## Facts About the Computer

```powershell
Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object Caption, Version, LastBootUpTime
Get-CimInstance -ClassName Win32_ComputerSystem | Select-Object Name, Manufacturer, Model, TotalPhysicalMemory
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object HotFixID, InstalledOn -First 10
```

## The Same on Many Servers

```powershell
$servers = 'srv01', 'srv02'
Invoke-Command -ComputerName $servers -ScriptBlock { Get-Volume } -ErrorVariable failed |
    Select-Object PSComputerName, DriveLetter, SizeRemaining
# Which servers didn't answer?
$failed
```

Needs WinRM: TCP 5985, or 5986 with a certificate.

## See also

- [PowerShell — Scripts](../../operations/scripts/index.md)
- [PowerShell — Security](../../security/index.md)
- [PowerCLI — Procedures](../../../../virtualization/vmware/products/powercli/operations/procedures.md)
