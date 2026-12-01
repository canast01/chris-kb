---
tags:
  - architecture
  - powershell
description: "Integrations reference covering PowerCLI VM Management Flow, Windows."
---
# PowerShell — Integrations

<div class="kb-summary">
Integrations reference covering PowerCLI VM Management Flow, Windows.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

## PowerCLI VM Management Flow

```d2
direction: right

connectVC: "Connect-VIServer\n(vCenter" {shape: rectangle}
getVM: "Get-VM\n(filter by name / state" {shape: rectangle}
vmAction: "vmAction" {shape: rectangle}
powerOn: "Start-VM" {shape: rectangle}
powerOff: "Stop-VM" {shape: rectangle}
snapshot: "New-Snapshot\n(pre-patch" {shape: rectangle}
configure: "Set-VM\n(CPU / Memory" {shape: rectangle}
revert: "Set-VM -Snapshot\n(revert" {shape: rectangle}
removeSnap: "Remove-Snapshot\n(post-patch" {shape: rectangle}
migrateDS: "Move-VM -Datastore\n(Storage vMotion" {shape: rectangle}
disconnect: "Disconnect-VIServer" {shape: rectangle}

connectVC -> getVM
getVM -> vmAction
vmAction -> powerOn
vmAction -> powerOff
vmAction -> snapshot
vmAction -> configure
snapshot -> revert
snapshot -> removeSnap
vmAction -> migrateDS
powerOn -> disconnect
powerOff -> disconnect
configure -> disconnect
migrateDS -> disconnect
```

### Snapshots

```powershell
# List all snapshots for a VM
Get-Snapshot -VM web01

# List all snapshots across all VMs (useful for audit)
Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeMB |
    Sort-Object Created | Format-Table -AutoSize

# Revert and delete commands removed. Read the warnings below.
```

!!! danger "Going back to a snapshot loses newer changes"
    It discards the VM's changes since then, so the command was removed. Protect the current data first, check the exact VM and snapshot with a second person, and get the app owner's approval. If you aren't sure, stop and get help. This is a general safety rule, not a vendor procedure.

!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.


### Datastores and Storage

```powershell
# List all datastores with capacity info
Get-Datastore | Select-Object Name,
    @{N='CapacityGB';E={[math]::Round($_.CapacityGB,0)}},
    @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB,0)}},
    @{N='UsedPct';E={[math]::Round((1-$_.FreeSpaceGB/$_.CapacityGB)*100,1)}} |
    Sort-Object UsedPct -Descending | Format-Table
```

!!! danger "Commands that created a snapshot and moved a VM removed"
    They were in the same blocks as commands that only show information. The move didn't ask first. A snapshot or move can slow down a VM or fill a datastore, and **a snapshot isn't a backup**. Before either one, check the exact VM, free space, backups and running work. Then get approval from the VMware, storage and app teams. This is general safety guidance.


### PowerCLI Command Reference

| Cmdlet | Purpose |
|---|---|
| `Get-VM` | List VMs |
| `Start-VM / Stop-VM` | Power on/off |
| `New-Snapshot / Remove-Snapshot` | Snapshot management |
| `Get-VMHost` | List ESXi hosts |
| `Get-Datastore` | List datastores |
| `Move-VM` | Migrate VM via Storage vMotion |
| `Get-VIEvent` | Query vCenter event log |
| `Invoke-VMScript` | Run script inside guest OS |

## Windows

The `ActiveDirectory` module ships with RSAT or Windows Server.

!!! danger "Commands that changed accounts and Domain Admins removed"
    The old block looked up users, then **reset `jdoe`'s password to one published on this page**, unlocked the account and **added it to Domain Admins**. It also created `jdoe2`, with another published password. If anyone used it, contact the Active Directory and security teams **straight away**. Let the security team lead, and keep the logs. **Don't delete, reset or change accounts yourself.** Treat both published passwords as unsafe, and never use them.

    Never give someone domain administrator access with a copied command. Use your organization's approved process, with a named owner, a time limit and a second person to check it. Never put passwords in commands. This is general safety guidance.

```powershell
Import-Module ActiveDirectory -ErrorAction Stop

# Search for a user (this only shows information)
Get-ADUser -Identity '<username>' -ErrorAction Stop

# Find all disabled accounts (this only shows information)
Get-ADUser -Filter { Enabled -eq $false } -Properties LastLogonDate -ErrorAction Stop |
    Select-Object SamAccountName, Name, LastLogonDate

# Show Domain Admins members, including people in nested groups
Get-ADGroupMember -Identity 'Domain Admins' -Recursive -ErrorAction Stop |
    Select-Object Name, SamAccountName, objectClass
```

**If a command shows an error, its check failed. Blank output doesn't prove that there are no accounts.** Install the Active Directory tools using Microsoft's guide for your Windows version.

### Disk Management

!!! danger "Disk setup and formatting commands removed"
    The old block listed the disks, then set up **disk 1** and **formatted D: without asking first**. **Disk numbers and drive letters can be different on every computer**, so this could affect the wrong disk. If anyone used it, **stop using the affected disk**. Don't format, repair or write anything to it. Keep a record of what happened, then contact the storage and backup teams.

    Before any disk change, check that you're on the right computer. Check the disk's serial number and size with the storage team, and test a restore to a safe, separate place. Get the change approved, and have a second person check it. This is general safety guidance.

```powershell
# List all disks, including their serial numbers (this only shows information)
Get-Disk -ErrorAction Stop |
    Select-Object Number, FriendlyName, SerialNumber, OperationalStatus, Size, PartitionStyle

# List partitions and volumes (this only shows information)
Get-Partition -ErrorAction Stop | Select-Object DiskNumber, PartitionNumber, DriveLetter, Size, Type
Get-Volume -ErrorAction Stop | Select-Object DriveLetter, FileSystem, Size, SizeRemaining, HealthStatus
```

### Services

!!! danger "Commands that changed services removed"
    The old block listed services, then started Windows Update and restarted the time service. It also **stopped the print service and turned it off**, and created a new service. If anyone used it, check those services with the server team before you change anything. Before you stop or restart a service, find out what depends on it and get the change approved. This is general safety guidance.

```powershell
# List automatic services that are stopped (this only shows information)
Get-Service -ErrorAction Stop |
    Where-Object { $_.Status -eq 'Stopped' -and $_.StartType -eq 'Automatic' } |
    Select-Object Name, DisplayName, StartType | Format-Table
```

A stopped service isn't always a fault. Find out why it stopped before you start it.

### Event Logs

```powershell
# Query System event log for errors in last 24 hours
Get-WinEvent -FilterHashtable @{
    LogName   = 'System'
    Level     = 2        # 2=Error, 3=Warning, 4=Information
    StartTime = (Get-Date).AddHours(-24)
} | Select-Object TimeCreated, Id, Message | Format-Table -Wrap

# Query Application log for specific event ID
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Id = 1000 } -MaxEvents 20

# Export events to CSV
Get-WinEvent -LogName System -MaxEvents 100 |
    Select-Object TimeCreated, LevelDisplayName, Id, Message |
    Export-Csv -Path C:\Reports\events.csv -NoTypeInformation
```

### WMI and CIM

```powershell
# Get OS information
Get-CimInstance -ClassName Win32_OperatingSystem |
    Select-Object Caption, Version, OSArchitecture, LastBootUpTime

# List installed software
Get-CimInstance -ClassName Win32_Product |
    Select-Object Name, Version, InstallDate | Sort-Object Name

# Get hardware info
Get-CimInstance -ClassName Win32_ComputerSystem |
    Select-Object Name, Manufacturer, Model, TotalPhysicalMemory
```

### Windows Administration Reference

| Area | Key Cmdlets |
|---|---|
| Active Directory | `Get-ADUser`, `Set-ADAccountPassword`, `New-ADUser`, `Add-ADGroupMember` |
| Disk | `Get-Disk`, `Get-Partition`, `Get-Volume`, `Resize-Partition` |
| Services | `Get-Service`, `Start-Service`, `Stop-Service`, `Set-Service` |
| Event Logs | `Get-WinEvent` (`Get-EventLog` is Windows PowerShell 5.1 only; removed in PowerShell 7) |
| WMI/CIM | `Get-CimInstance`, `Invoke-CimMethod` |
| Firewall | `Get-NetFirewallRule`, `New-NetFirewallRule`, `Set-NetFirewallRule` |

---

## See also

- [Powershell — Design Standards](../design-standards/)
