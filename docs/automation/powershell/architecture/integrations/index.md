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
# Create a snapshot before patching
New-Snapshot -VM web01 -Name 'Pre-patch-$(Get-Date -Format yyyyMMdd)' `
    -Description 'Snapshot before OS patching' -Memory:$false -Quiesce:$false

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

# Move a VM to a different datastore
Move-VM -VM web01 -Datastore (Get-Datastore 'SSD-01') -Confirm:$false
```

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

```powershell
# Install RSAT AD tools (Windows 10/11)
Add-WindowsCapability -Online -Name Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0

Import-Module ActiveDirectory

# Search for a user
Get-ADUser -Filter { SamAccountName -eq 'jdoe' } -Properties *

# Find all disabled accounts
Get-ADUser -Filter { Enabled -eq $false } -Properties LastLogonDate |
    Select-Object SamAccountName, Name, LastLogonDate

# Reset a password
Set-ADAccountPassword -Identity jdoe -Reset `
    -NewPassword (ConvertTo-SecureString 'NewP@ss1' -AsPlainText -Force)

# Unlock a locked account
Unlock-ADAccount -Identity jdoe

# Create a new user
New-ADUser -Name "Jane Doe" -SamAccountName jdoe2 -UserPrincipalName jdoe2@example.com `
    -AccountPassword (ConvertTo-SecureString 'TempP@ss1' -AsPlainText -Force) `
    -Enabled $true -Path "OU=Staff,DC=example,DC=com"

# Add user to a group
Add-ADGroupMember -Identity "Domain Admins" -Members jdoe
```

### Disk Management

```powershell
# List all disks
Get-Disk | Select-Object Number, FriendlyName, Size, PartitionStyle, OperationalStatus

# List partitions and volumes
Get-Partition | Select-Object DiskNumber, PartitionNumber, DriveLetter, Size, Type
Get-Volume | Select-Object DriveLetter, FileSystem, Size, SizeRemaining, HealthStatus

# Initialize and format a new disk
Initialize-Disk -Number 1 -PartitionStyle GPT
New-Partition -DiskNumber 1 -UseMaximumSize -DriveLetter D
Format-Volume -DriveLetter D -FileSystem NTFS -NewFileSystemLabel 'Data' -Confirm:$false

# Resize a partition (extend to fill available space)
$maxSize = (Get-PartitionSupportedSize -DriveLetter C).SizeMax
Resize-Partition -DriveLetter C -Size $maxSize
```

### Services

```powershell
# List services with status
Get-Service | Where-Object { $_.Status -eq 'Stopped' -and $_.StartType -eq 'Automatic' } |
    Select-Object Name, DisplayName, StartType | Format-Table

# Start, stop, restart
Start-Service -Name wuauserv
Stop-Service -Name Spooler -Force
Restart-Service -Name W32Time

# Change start type
Set-Service -Name Spooler -StartupType Disabled

# Create a new service
New-Service -Name MyService -BinaryPathName 'C:\Services\myapp.exe' `
    -DisplayName 'My Application Service' -StartupType Automatic -Description 'Runs myapp'
```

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
