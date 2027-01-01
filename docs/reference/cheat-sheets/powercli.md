---
tags:
  - reference
  - vmware
  - powercli
description: "PowerCLI commands to connect and to report on VMs, hosts, datastores, snapshots and network."
---
# PowerCLI Cheat Sheet

<div class="kb-summary">
Commands to connect and to make simple reports. For changes, use the steps on the linked pages.

*Applies to: VMware PowerCLI 13 and vCenter 8.0*
</div>

## Connect

```powershell
$conn = Connect-VIServer -Server vcenter.example.com -Credential (Get-Credential)

# When you're done
Disconnect-VIServer -Server $conn -Confirm:$false
```

Use `-Server $conn` in every command. Without it, a command runs on **every** vCenter you're connected to.

## Look

| Command | What it shows |
|---|---|
| `Get-VM -Server $conn` | VMs |
| `Get-VMHost -Server $conn` | Hosts |
| `Get-Cluster -Server $conn` | Clusters |
| `Get-Datastore -Server $conn` | Datastores and free space |
| `Get-VDPortgroup -Server $conn` | Port groups on distributed switches |
| `Get-VM -Server $conn \| Get-Snapshot` | Snapshots |
| `Get-VIEvent -Server $conn -MaxSamples 100` | The latest events |

## Small reports

```powershell
# Snapshots older than 3 days
Get-VM -Server $conn | Get-Snapshot |
    Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, SizeGB

# Datastores with less than 20% free
Get-Datastore -Server $conn |
    Where-Object { $_.CapacityGB -gt 0 -and $_.FreeSpaceGB / $_.CapacityGB -lt 0.2 } |
    Select-Object Name, FreeSpaceGB, CapacityGB

# Save a list of VMs
Get-VM -Server $conn |
    Select-Object Name, PowerState, NumCpu, MemoryGB, VMHost |
    Export-Csv -Path vms.csv -NoTypeInformation
```

## Before you change something

- Add `-WhatIf`. It shows what the command would do, and changes nothing
- Look at the list first: run the `Get-` part alone
- Don't add `-Confirm:$false` to a command that you haven't tested
- `Remove-VM -DeletePermanently` deletes the disks too

`Set-VMHost -State Maintenance` can wait for a long time if VMs can't move. On vSAN, also choose `-VsanDataMigrationMode`.

## See also

- [Procedures](../../virtualization/vmware/products/powercli/operations/procedures.md)
- [Command reference](../../virtualization/vmware/products/powercli/operations/cli-reference.md)
- [Scripts](../../virtualization/vmware/products/powercli/operations/scripts.md)
