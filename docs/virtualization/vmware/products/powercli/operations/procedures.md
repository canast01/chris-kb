---
tags:
  - operations
  - powercli
  - vmware
description: "Safe PowerCLI steps that check each target before they change anything."
---
# PowerCLI — Procedures

<div class="kb-summary">
Safe PowerCLI steps that check each target before they change anything.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

choose_one_vcenter: "Choose one vCenter" {shape: rectangle}
find_exactly_one_object: "Find exactly one object" {shape: rectangle}
preview_the_change: "Preview the change" {shape: rectangle}
approve_and_run_it: "Approve and run it" {shape: rectangle}
check_the_result: "Check the result" {shape: rectangle}

choose_one_vcenter -> find_exactly_one_object
find_exactly_one_object -> preview_the_change
preview_the_change -> approve_and_run_it
approve_and_run_it -> check_the_result
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

In these examples, `$conn` is one vCenter connection. See
[Sign in](../security/authentication.md#sign-in). **If a command fails or finds the wrong
number of objects, stop.** Don't turn off PowerCLI's confirmations.

## Find exactly one object

Names can contain wildcards, and can be the same in different folders. Check the full
details before you use an object:

```powershell
$vm = @(Get-VM -Name 'app01' -Server $conn -ErrorAction Stop | Where-Object Name -eq 'app01')
if ($vm.Count -ne 1) { throw "Found $($vm.Count) VMs" }
$vm[0] | Format-List Name, Id, Folder, VMHost, PowerState
```

Never name a variable `$host`. PowerShell already uses it and **won't let you change it**.
Use `$vmHost` instead.

## Put Host in Maintenance Mode

Run the [health check](health-checks.md#run-this-routine) first. Make sure the cluster can
run without this host, and check DRS, HA and VMs that can't move. `-Evacuate` **doesn't
guarantee that every VM moves**. It can wait for VMs that you have to turn off.

!!! danger "If the host uses vSAN"
    Don't use these steps until you've checked vSAN health and free space, and chosen a
    data migration mode with the vSAN guide. **The wrong choice can make data unavailable.**

```powershell
$vmHost = @(Get-VMHost -Name 'esx01.example.com' -Server $conn -ErrorAction Stop | Where-Object Name -eq 'esx01.example.com')
if ($vmHost.Count -ne 1) { throw "Found $($vmHost.Count) hosts" }
Get-VM -Location $vmHost[0] -Server $conn | Select-Object Name, PowerState
Set-VMHost -VMHost $vmHost[0] -State Maintenance -WhatIf
```

After approval, for a host that **doesn't use vSAN**:

```powershell
$task = Set-VMHost -VMHost $vmHost[0] -State Maintenance -RunAsync
$task
```

If DRS isn't fully automated, powered-on VMs must be moved or turned off before this can
finish. Review the DRS recommendations for **this host**, and follow
[Broadcom's maintenance mode steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/activate-maintenance-mode-for-a-host-on-vsphere.html).
Then wait for the task:

```powershell
Wait-Task -Task $task -ErrorAction Stop
Get-VMHost -Id $vmHost[0].Id -Server $conn | Select-Object Name, ConnectionState
Get-VM -Location $vmHost[0] -Server $conn | Select-Object Name, PowerState
```

Start work only if the state is `Maintenance` and you've checked any VMs still listed.
Afterwards, make sure the host is healthy, then bring it back:

```powershell
Set-VMHost -VMHost $vmHost[0] -State Connected
```

## Remove one snapshot

A snapshot **isn't a backup**. Check with the app and backup teams, make sure no backup job
is using it, and check free space. Look at the **whole snapshot tree**, not just its age:

```powershell
# Find exactly one VM first, as shown above
$snapshots = @(Get-Snapshot -VM $vm[0] -Server $conn -ErrorAction Stop)
$snapshots | Select-Object Name, Id, Created, SizeGB, @{N='Parent';E={$_.ParentSnapshot.Name}}, IsCurrent

# Copy the exact ID from the list
$snapshot = @($snapshots | Where-Object Id -eq '<snapshot-id>')
if ($snapshot.Count -ne 1) { throw "Found $($snapshot.Count) snapshots" }
Remove-Snapshot -Snapshot $snapshot[0] -WhatIf

# After approval. Read the confirmation
Remove-Snapshot -Snapshot $snapshot[0]
```

!!! danger "Don't use -RemoveChildren for cleanup"
    It also removes the snapshots **under** the one you choose, even if they're newer.
    Going back to a snapshot is different. It **discards the VM's changes since then**.

Afterwards, check the task, the VM and whether its disks need consolidation.

## VM Clone from Template

Check the template, customization, network, storage and IP address. Clone **one test VM**
and check it before you make more. Don't wait a fixed time before you power it on. Wait for
the clone task to finish, then check the VM. See
[VM tasks](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/virtual-machine-administration.html).

## Create a VM from Scratch

Follow your build standard, and read the full help for your module version. Check the guest
type, storage, network and boot settings before the first start:

```powershell
Get-Help New-VM -Full
```

## Resize VM Hardware (CPU and Memory)

Check licenses, hot-add, reservations and capacity. Plan an outage if needed. Use the single
VM you found above:

```powershell
Set-VM -VM $vm[0] -NumCpu 8 -MemoryGB 32 -WhatIf

# After approval. Read the confirmation
Set-VM -VM $vm[0] -NumCpu 8 -MemoryGB 32
Get-VM -Id $vm[0].Id -Server $conn | Select-Object Name, NumCpu, MemoryGB, PowerState
```

If the VM must be off, shut down its guest system and make sure it's off first. Set a time
limit for waiting. Don't force it off just because the wait was long.

## Bulk VM Power Operations

Don't start every powered-off VM in a folder, because **some may have been off before you
began**. Save a list of exact VM IDs, their power states and their start order. Get it
approved, and then work in small groups.

## Storage vMotion (Datastore Migration)

Moving a VM to a datastore can move **all its disks**, even if only one was on the old
datastore. Check every disk, snapshot, storage policy and the free space. The host needs
access to both datastores. Move one VM first:

```powershell
Get-HardDisk -VM $vm[0] | Select-Object Name, CapacityGB, StorageFormat, Filename
$store = @(Get-Datastore -Name 'Datastore02' -Server $conn | Where-Object Name -eq 'Datastore02')
if ($store.Count -ne 1) { throw "Found $($store.Count) datastores" }
Move-VM -VM $vm[0] -Datastore $store[0] -WhatIf
```

After approval, run the last command without `-WhatIf`. Only change the disk format if
that's part of the plan. Then check every disk's location, format and storage policy. See
[Storage vMotion](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/virtual-machine-administration/move-a-virtual-machine-on-a-different-datastore-using-storage-vmotion.html).

## Network — Portgroup Changes

Don't choose network adapters by port group **name** alone. Different switches can use the
same name. Check the switch, port group ID, VLAN, VM and adapter. Change **one adapter**,
then test the app before you change more.

## Tags

Find exactly one category, tag and object. Names alone may not be enough. Preview the
change, then check it:

```powershell
$tag = @(Get-Tag -Name 'Production' -Category 'Environment' -Server $conn)
if ($tag.Count -ne 1) { throw "Found $($tag.Count) tags" }
New-TagAssignment -Entity $vm[0] -Tag $tag[0] -Server $conn -WhatIf
```

## Permissions

Use the [access steps](../security/access-control.md#assign-a-role). Don't use wildcards to
remove access.

## Cluster — DRS and HA Configuration

Check the current settings before you change them. Don't apply every DRS recommendation
without reading each one:

```powershell
$cluster = @(Get-Cluster -Name 'Production' -Server $conn | Where-Object Name -eq 'Production')
if ($cluster.Count -ne 1) { throw "Found $($cluster.Count) clusters" }
$cluster[0] | Format-List Name, HAEnabled, HAAdmissionControlEnabled, DrsEnabled, DrsAutomationLevel
Get-DrsRecommendation -Cluster $cluster[0] | Format-List *
```

## vSAN — Health and Disk Groups

Use the [vSAN health check](health-checks.md#individual-checks).

!!! danger "Don't remove a disk group from a script"
    Follow the vSAN guide for your version and cluster type. Check object health, resyncs,
    free space and what will happen to the data. Find the exact disk group by its ID, **not
    the first one listed**. Stop if anything is unclear.

## Host Profile — Check Compliance

This only checks one host. Applying a profile can change its network and storage settings,
and may need maintenance mode:

```powershell
Test-VMHostProfileCompliance -VMHost $vmHost[0] -Server $conn
```

Review each difference, then follow
[Broadcom's host profile steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/apply-a-host-profile-to-a-host-on-vsphere.html).
The current command is `Invoke-VMHostProfile`. Don't use that guide's `-Confirm:$false`.

## Query vCenter Events

```powershell
$since = (Get-Date).AddHours(-24)
$events = @(Get-VIEvent -Entity $vmHost[0] -Start $since -MaxSamples 1000 -ErrorAction Stop)
"Events: $($events.Count)"
$events | Select-Object CreatedTime, UserName, FullFormattedMessage
```

If you get exactly 1,000 events, there may be more. Use a shorter time range. No events
doesn't prove that nothing happened.

## Verify

- Every command used the right vCenter and **exactly one** approved object
- Each task succeeded, and you checked the object again afterwards
- The [health check](health-checks.md#run-this-routine) returns the result you expect
- Apps and backups work, and you've closed your vCenter connection

---

## See also

- [PowerCLI — Health Checks](../health-checks/)
- [PowerCLI — CLI Reference](../cli-reference/)
- [PowerCLI — Common Issues](../../troubleshooting/common-issues/)
