---
tags:
  - operations
  - powercli
  - vmware
description: "Common PowerCLI commands, with the ones that make changes clearly marked."
---
# PowerCLI — CLI Reference

<div class="kb-summary">
Common PowerCLI commands, with the ones that make changes clearly marked.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — CLI Reference](../../../../../assets/virtualization-vmware-powercli-operations-cli-reference.svg)

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

`$conn` is one vCenter connection. See
[Sign in](../security/authentication.md#sign-in). Before you use a command, check its help:

```powershell
Get-Help Get-VM -Full
Get-Command -Module VMware.VimAutomation.Core
```

## VM Management

```powershell
Get-VM -Server $conn | Select-Object Name, Id, PowerState, NumCpu, MemoryGB
Get-VMHost -Server $conn | Get-VM | Select-Object Name, VMHost
Get-Cluster -Server $conn | Get-VM | Select-Object Name, VMHost
```

`Stop-VM` turns a VM off, like **unplugging it**. `Stop-VMGuest` asks the guest system to
shut down, and needs VMware Tools. Use
[the safe steps](procedures.md#find-exactly-one-object) before you make changes.

## Host Operations

```powershell
Get-VMHost -Server $conn | Select-Object Name, Id, ConnectionState, Version, Build
Get-VMHost -Server $conn | Get-VMHostService | Select-Object VMHost, Key, Running, Policy
Get-VMHost -Server $conn | Get-VMHostNtpServer
```

See [maintenance mode](procedures.md#put-host-in-maintenance-mode). Don't copy advanced
settings from another host.

## Cluster Management

```powershell
Get-Cluster -Server $conn | Select-Object Name, Id, HAEnabled, DrsEnabled, VsanEnabled
Get-Cluster -Server $conn | Get-DrsRecommendation
```

Read each recommendation. `Invoke-DrsRecommendation` **applies it and can move VMs**.

## Datastore and Storage

```powershell
Get-Datastore -Server $conn | Select-Object Name, Id, State, CapacityGB, FreeSpaceGB
Get-VM -Server $conn | Get-HardDisk | Select-Object Parent, Name, CapacityGB, Filename
```

## vSAN Operations

Use [the health check](health-checks.md#individual-checks). `Test-VsanClusterHealth` is the
correct command. **`Get-VsanClusterHealthSummary` doesn't exist.**

## Snapshots

```powershell
Get-VM -Server $conn | Get-Snapshot | Select-Object VM, Name, Id, Created, SizeGB
```

To remove one, use [the safe steps](procedures.md#remove-one-snapshot). **Don't use
`-RemoveChildren` for cleanup.**

## Tags and Custom Attributes

```powershell
Get-TagCategory -Server $conn | Select-Object Name, Id, Cardinality
Get-Tag -Server $conn | Select-Object Name, Id, Category
Get-CustomAttribute -Server $conn | Select-Object Name, TargetType
```

## Long-running tasks

With `-RunAsync`, PowerCLI returns a task **before the work is done**. The saved task object
doesn't update itself. Use `Wait-Task`, then check both the task and the object. See
[asynchronous commands](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-vsphere-powercli-specific-concepts/running-powercli-cmdlets-asynchronously.html).

## Verify

- You used `-Server`, and found the right number of objects
- You checked the command's help for your module version
- You checked errors, task results and the final object

---

## See also

- [PowerCLI — Procedures](../procedures/)
- [PowerCLI — Scripts](../scripts/)
- [PowerCLI — Health Checks](../health-checks/)
