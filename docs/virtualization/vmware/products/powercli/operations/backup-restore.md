---
tags:
  - operations
  - powercli
  - vmware
description: "How to export vSphere lists for review, and why they are not backups."
---
# PowerCLI — Backup & Restore

<div class="kb-summary">
How to export vSphere lists for review, and why they are not backups.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

use_real_vm_and_vcenter_backups: "Use real VM and vCenter backups" {shape: rectangle}
export_read_only_lists: "Export read-only lists" {shape: rectangle}
protect_the_files: "Protect the files" {shape: rectangle}
compare_the_changes: "Compare the changes" {shape: rectangle}
test_real_restores: "Test real restores" {shape: rectangle}

use_real_vm_and_vcenter_backups -> export_read_only_lists
export_read_only_lists -> protect_the_files
protect_the_files -> compare_the_changes
compare_the_changes -> test_real_restores
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

!!! danger "These files aren't backups"
    A CSV file **can't restore a VM or vCenter**. Use VM backups and vCenter's own backup,
    and test restoring both. Some of the old export code on this page couldn't run, so
    check that you have the files you expect.

## Export VM Configuration

Names can be the same, so save the **ID and vCenter** as well. These files contain
information about your systems, so protect them:

```powershell
$conn = Connect-VIServer -Server vc.example.com -NotDefault -ErrorAction Stop
try {
    $vms = @(Get-VM -Server $conn -ErrorAction Stop)
    if ($vms.Count -eq 0) { throw 'No VMs were listed. Check your access' }
    $vms | Select-Object @{N='vCenter';E={$conn.Name}}, Name, Id, PowerState, NumCpu, MemoryGB |
        Export-Csv -Path ./vm-list.csv -NoTypeInformation -NoClobber -ErrorAction Stop

    $vms | Get-HardDisk -ErrorAction Stop |
        Select-Object @{N='VM';E={$_.Parent.Name}}, @{N='VMId';E={$_.ParentId}}, Name, CapacityGB, StorageFormat, Filename |
        Export-Csv -Path ./vm-disks.csv -NoTypeInformation -NoClobber -ErrorAction Stop
}
finally { Disconnect-VIServer -Server $conn -Confirm:$false }
```

Check for errors, open both files and compare the number of VMs. `-NoClobber` stops the
command replacing an existing file. If an export fails, **don't use its partial file**.

## Export Permissions and Roles

Use the [read-only access commands](../security/access-control.md#audit-existing-permissions).
They don't show everyone's full access. **Never import permissions straight from a CSV
file.** Review each one, and test it.

## Tags and Storage Policies

Use your vCenter backup to recover these. A simple CSV file doesn't save all their rules,
IDs and links. Don't restore tags by name only, or hide errors while you do it.

## Save Module Inventory

```powershell
Get-Module -ListAvailable -Name VMware*, VCF* |
    Select-Object Name, Version, Path |
    Export-Csv -Path ./powercli-modules.csv -NoTypeInformation -NoClobber
```

Install from your approved source and test each version. Don't turn this list into a script
that uses `-Force` or `-AllowClobber`.

## Restore from Exports

You can't restore from these files. Use them to find differences, then use your **approved
backup** or change process. Check IDs and settings, not just names.

## Verify

- Every file was saved with no errors, and has the expected number of rows
- The files are protected, and deleted when they're no longer needed
- You've tested restoring **real** VM and vCenter backups

---

## See also

- [PowerCLI — Procedures](../procedures/)
- [PowerCLI — Common Issues](../../troubleshooting/common-issues/)
- [PowerCLI — Health Checks](../health-checks/)
