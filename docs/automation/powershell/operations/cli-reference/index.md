---
tags:
  - operations
  - powershell
description: "PowerShell is Microsoft's cross-platform command shell and scripting language. Unlike the old CMD prompt, PowerShell works with objects — every command..."
---
# PowerShell — CLI Reference

<div class="kb-summary">
PowerShell is Microsoft's cross-platform command shell and scripting language. Unlike the old CMD prompt, PowerShell works with objects — every command outputs structured data you can pipe, filter, sort, and transform.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

 The `VCF.PowerCLI` module (successor to the deprecated `VMware.PowerCLI` module — [PowerShell Gallery](https://www.powershellgallery.com/packages/VMware.PowerCLI)) extends PowerShell with hundreds of cmdlets for managing vSphere, making it the primary automation tool for VMware infrastructure.

> Works on Windows, macOS, and Linux (PowerShell 7+). VMware PowerCLI requires `Install-Module VCF.PowerCLI`.

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Script Execution Pipeline

```d2
direction: right

readHost: "Read-Host / param()\n(user input / args" {shape: rectangle}
processLogic: "Process Logic\n(filter / transform / query" {shape: rectangle}
exportCsv: "Export-Csv\n(or ConvertTo-Json" {shape: rectangle}
sendEmail: "Send-MailMessage\n(email report" {shape: rectangle}
logResult: "Out-File / Add-Content\n(log file" {shape: rectangle}

readHost -> processLogic
processLogic -> exportCsv
exportCsv -> sendEmail
processLogic -> logResult
```

---

## Files & Filesystem

PowerShell cmdlets for navigating directories, reading and writing files, and working with CSV and JSON data. These work the same on Windows and Linux.

```powershell
# Navigation
Get-Location
Set-Location C:\scripts
Get-ChildItem
Get-ChildItem -Recurse -Filter "*.ps1"

# File operations
New-Item -Path ".\file.txt" -ItemType File
Copy-Item source.txt dest.txt
Move-Item source.txt dest\
Remove-Item file.txt
Get-Content file.txt
Set-Content file.txt "content"
Add-Content file.txt "new line"

# CSV / JSON
Import-Csv data.csv
Export-Csv -Path output.csv -NoTypeInformation
$obj | ConvertTo-Json
$json | ConvertFrom-Json

# Test path (returns true/false — useful in scripts)
Test-Path "C:\scripts\file.ps1"
```

---

## Remoting (PSSession)

PowerShell Remoting lets you run commands on remote machines as if you were logged in. `Invoke-Command` can target dozens of servers at once — essential for large-scale administration.

```powershell
# Interactive session on a remote host
Enter-PSSession -ComputerName <host>
Exit-PSSession

# Persistent session (reuse for multiple commands)
$session = New-PSSession -ComputerName <host>
Invoke-Command -Session $session -ScriptBlock { Get-Service }
Remove-PSSession $session

# Run the same command on multiple hosts in parallel
$servers = @("srv1", "srv2", "srv3")
Invoke-Command -ComputerName $servers -ScriptBlock { hostname }
```

---

## Services & Processes

Query, start, stop, and configure Windows services. Find and kill processes. These are the operational building blocks for Windows system administration.

```powershell
# Services
Get-Service
Get-Service -Name <name>
Start-Service <name>
Stop-Service <name>
Restart-Service <name>
Set-Service -Name <name> -StartupType Automatic

# Processes
Get-Process
Get-Process -Name <name>
Stop-Process -Name <name>
Stop-Process -Id <pid> -Force
```

---

## Error Handling

Control what happens when a cmdlet fails. The default is to keep running — change `$ErrorActionPreference` or use `-ErrorAction` to make failures terminate, or suppress them silently.

```powershell
# Try/catch — catch terminating errors
try {
    Get-VM -Name "nonexistent" -ErrorAction Stop
} catch {
    Write-Error "Failed: $_"
}

# Global error behavior
$ErrorActionPreference = "Stop"      # terminate on any error
$ErrorActionPreference = "Continue"  # default — log and keep going

# Per-command error behavior
Get-VM -Name "test" -ErrorAction SilentlyContinue   # suppress errors
Get-VM -Name "test" -ErrorAction Stop               # force terminating
```

---

## VMware PowerCLI

PowerCLI is the official VMware module for managing vSphere from PowerShell. It connects to vCenter and lets you manage VMs, hosts, clusters, datastores, and more with full scripting capability.

```powershell
# Install and configure
Install-Module VCF.PowerCLI -Scope CurrentUser
Set-PowerCLIConfiguration -InvalidCertificateAction Ignore -Confirm:$false
Set-PowerCLIConfiguration -ParticipateInCeip $false -Confirm:$false

# Connect / disconnect
Connect-VIServer -Server <vcenter> -Credential (Get-Credential)
Disconnect-VIServer -Confirm:$false

# VMs — list and filter
Get-VM
Get-VM -Name <name>
Get-VM | Where-Object { $_.PowerState -eq "PoweredOff" }

# VM power operations
Start-VM -VM <name>
Stop-VM -VM <name> -Confirm:$false
Restart-VM -VM <name> -Confirm:$false
Suspend-VM -VM <name>

# VM configuration
Get-VM <name> | Get-HardDisk
Get-VM <name> | Get-NetworkAdapter
Set-VM -VM <name> -NumCpu 4 -MemoryGB 16 -Confirm:$false

# Snapshots
Get-Snapshot -VM <name>
New-Snapshot -VM <name> -Name "pre-patch" -Memory:$false -Quiesce:$false
# Revert and delete commands removed. Read the warnings below.

# Hosts
Get-VMHost
Get-VMHost -Name <hostname>
Get-VMHost | Select-Object Name, PowerState, ConnectionState, Version
Set-VMHost -VMHost <host> -State Maintenance

# Clusters
Get-Cluster
Get-Cluster <name> | Get-VMHost
Get-Cluster | Get-VM

# Datastores
Get-Datastore
Get-Datastore | Select-Object Name, CapacityGB, FreeSpaceGB
Get-Datastore | Where-Object { ($_.FreeSpaceGB / $_.CapacityGB) -lt 0.2 }

# vSAN
Get-VsanView
Get-VsanClusterConfiguration -Cluster <cluster>

# Resource pools
Get-ResourcePool
Get-ResourcePool -Name <name> | Get-VM

# vCenter events
Get-VIEvent -MaxSamples 100
Get-VIEvent -Start (Get-Date).AddHours(-24)

# Tags
Get-Tag
Get-TagCategory
New-Tag -Name <tag> -Category <category>
Get-VM <name> | Get-TagAssignment
New-TagAssignment -Tag <tag> -Entity (Get-VM <name>)
```

!!! danger "Going back to a snapshot loses newer changes"
    It discards the VM's changes since then, so the command was removed. Protect the current data first, check the exact VM and snapshot with a second person, and get the app owner's approval. If you aren't sure, stop and get help. This is a general safety rule, not a vendor procedure.

!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.


---

## Reporting

Generate reports from PowerCLI data — export VM inventories to CSV, produce host utilization summaries, or audit snapshot usage across the environment.

```powershell
# VM inventory to CSV
Get-VM | Select-Object Name, PowerState, NumCpu, MemoryGB,
    @{N="Datastore";E={($_ | Get-Datastore).Name}} |
    Export-Csv -Path vm_inventory.csv -NoTypeInformation

# Host utilization summary
Get-VMHost | Select-Object Name, Version,
    @{N="CPU%";E={[math]::Round($_.CpuUsageMhz / $_.CpuTotalMhz * 100, 1)}},
    @{N="Mem%";E={[math]::Round($_.MemoryUsageGB / $_.MemoryTotalGB * 100, 1)}} |
    Format-Table

# Snapshot report — sorted by size
Get-VM | Get-Snapshot |
    Select-Object VM, Name, Created,
    @{N="SizeGB";E={[math]::Round($_.SizeGB, 2)}} |
    Sort-Object SizeGB -Descending
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [PowerShell — Procedures](../procedures/)
- [PowerShell — Scripts](../scripts/)
- [PowerShell — Health Checks](../health-checks/)
