---
tags:
  - windows
  - operations
description: "Everyday Windows Server commands: system, services, disks, network, firewall, events, updates, users and remote sessions, with the ones that change something marked."
---
# Windows Server — CLI Reference

<div class="kb-summary">
The everyday Windows Server commands, and which ones change something.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Look first"
b: "Agree on the change"
c: "Change one thing"
d: "Check again"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** a normal account for most reads. Administrator for changes and for the Security log
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

Commands under **Look** only read. Commands under **Change** do what they say, right away.

## System

**Look:**

```powershell
Get-ComputerInfo -Property WindowsProductName, OsVersion, OsBuildNumber, OsLastBootUpTime
Get-WindowsFeature | Where-Object Installed
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 10
```

**Change:**

```powershell
Rename-Computer -NewName <new-name>
Restart-Computer
Install-WindowsFeature <feature> -IncludeManagementTools
```

## Processes and Services

**Look:**

```powershell
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, Id, CPU, WorkingSet
Get-Service <name> | Select-Object Status, StartType, DependentServices
Get-CimInstance Win32_Service -Filter "StartMode='Auto' AND State<>'Running'" | Select-Object Name, State, ExitCode
```

`CPU` is the total processor time since the process started, not what it uses now. Some automatic services stop by themselves when they have nothing to do, so a stopped one isn't always a problem.

**Change:**

```powershell
Restart-Service <name>
Set-Service <name> -StartupType Automatic
```

## Disks

**Look:**

```powershell
Get-Volume | Select-Object DriveLetter, FileSystemLabel, HealthStatus, SizeRemaining, Size
Get-Disk | Select-Object Number, FriendlyName, OperationalStatus, HealthStatus, PartitionStyle
Get-PhysicalDisk | Select-Object FriendlyName, HealthStatus, OperationalStatus
```

**Change:** see [Add a data disk](../procedures/index.md#add-a-data-disk) and [Grow a drive](../procedures/index.md#grow-a-drive).

## Network

**Look:**

```powershell
Get-NetIPConfiguration
Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Select-Object LocalAddress, LocalPort, OwningProcess
Test-NetConnection <server> -Port <port>
Resolve-DnsName <name>
```

**Change:**

```powershell
Set-DnsClientServerAddress -InterfaceAlias "<adapter>" -ServerAddresses <dns-1>,<dns-2>
Clear-DnsClientCache
```

## Firewall

**Look:**

```powershell
Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction
Get-NetFirewallRule -DisplayGroup "Remote Desktop" | Select-Object DisplayName, Enabled, Profile
```

**Change:**

```powershell
New-NetFirewallRule -DisplayName "<rule-name>" -Direction Inbound -Protocol TCP -LocalPort <port> -RemoteAddress <allowed-subnet> -Action Allow
```

!!! warning "Don't block port 445 to stop SMBv1"
    Every version of Windows file sharing uses port 445, so that rule stops all of it. [Remove SMBv1](../../security/hardening/index.md#remove-smbv1) instead.

## Event Logs

**Look:**

```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2; StartTime=(Get-Date).AddDays(-1)}
Get-WinEvent -ListLog System, Application, Security | Select-Object LogName, MaximumSizeInBytes, RecordCount
```

Level 1 is critical and level 2 is error. If nothing matches, the first command says that no events were found.

**Export a log** before you clear or resize it:

```cmd
wevtutil epl System C:\Temp\System.evtx
```

## Time

**Look:**

```cmd
w32tm /query /status
w32tm /query /source
```

The service is called `W32Time`, not `w32tm`.

## Users and Groups

**Look:**

```powershell
Get-LocalUser | Select-Object Name, Enabled, LastLogon, PasswordLastSet
Get-LocalGroupMember -Group Administrators
```

**Change:**

```powershell
Add-LocalGroupMember -Group "<group>" -Member "<domain>\<user-or-group>"
Remove-LocalGroupMember -Group "<group>" -Member "<domain>\<user-or-group>"
```

## Remote Desktop Sessions

| Command | What it does |
|---|---|
| `quser` | Lists who is logged in, with the session ID |
| `tsdiscon <id>` | Disconnects the session. Its programs keep running |
| `logoff <id>` | Ends the session. **Unsaved work is lost** |

## Work on Another Server

```powershell
Test-WSMan <server>
Enter-PSSession <server>
Invoke-Command -ComputerName <server-1>,<server-2> -ScriptBlock { Get-Service W32Time }
```

## Repair System Files

```cmd
DISM /Online /Cleanup-Image /RestoreHealth
sfc /scannow
```

Run them in this order. See [An update fails](../../troubleshooting/common-issues/index.md#an-update-fails).

## See also

- [Windows Server — Procedures](../procedures/index.md)
- [Windows Server — Scripts](../scripts/index.md)
- [Windows commands (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/windows-commands)
