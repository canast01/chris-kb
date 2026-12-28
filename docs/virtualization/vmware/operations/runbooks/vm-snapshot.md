---
tags:
  - operations
  - vmware
description: "How to take, revert and remove VM snapshots. Snapshots are not backups."
---
# VM Snapshot Runbook

<div class="kb-summary">
Take a snapshot before a change, and remove it when the change works. Snapshots are not backups.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! warning "Keep snapshots short"
    Broadcom's advice is **no longer than 72 hours**, and at most **2 to 3** in a chain ([KB 318825](https://knowledge.broadcom.com/external/article/318825)). A snapshot grows until you remove it, slows the VM down, and can fill the datastore.

```d2
direction: down

a: "Snapshot already there?" {shape: diamond}
s: "Stop. Ask who owns it"
b: "Enough free space?" {shape: diamond}
f: "Stop. Free space first"
t: "Take the snapshot"
c: "Do the change"
o: "Does the app work?" {shape: diamond}
r: "Remove the snapshot"
v: "Go back to the snapshot.\nNeeds approval"
k: "Check: needs\nconsolidation?"

a -> s: yes
a -> b: no
b -> f: no
b -> t: yes
t -> c -> o
o -> r: yes
o -> v: no
v -> r
r -> k
```

## Before you begin

- **A real backup** exists, from today if possible
- **Access:** the snapshot permissions on this VM
- **The app owner agrees.** For databases and domain controllers, ask how they want to roll back
- **Not supported:** physical-mode raw disks (RDM), shared-bus disks, passthrough PCI devices, and iSCSI disks connected inside the guest

## Step 1: Check first

```powershell
$vm = Get-VM -Name '<vm-name>' -ErrorAction Stop
Get-Snapshot -VM $vm | Select-Object Name, Created, SizeGB, Description
Get-Datastore -RelatedObject $vm | Select-Object Name, CapacityGB, FreeSpaceGB
$vm.ExtensionData.Runtime.ConsolidationNeeded
```

Go on only if there's no snapshot, the last line is `False`, and there's plenty of free space. A snapshot can grow as large as the disks themselves.

## Step 2: Take the snapshot

1. Select the VM, open the **Snapshots** tab, and select **Take Snapshot**.
2. Use a clear name, such as `CHG12345 before patch`. Write the owner and the removal date in the description.
3. Choose one:

| Choice | When you go back |
|---|---|
| Neither box | The VM is **off**. Its disks are as after a power cut |
| **Quiesce guest file system** | The VM is **off**. Its files are in a clean state. Needs VMware Tools |
| **Include memory** | The VM is **running**, as it was. Takes longer, and the VM may pause for a moment |

You can't use both boxes together. With PowerCLI:

```powershell
New-Snapshot -VM $vm -Name 'CHG12345 before patch' -Description 'Owner: <name>. Remove by <date>' -Quiesce
```

## Step 3: The change failed: go back

!!! danger "Going back to a snapshot loses newer changes"
    Everything written since the snapshot is gone. Save the current data first, check the VM and the snapshot with a second person, and get the app owner's approval.

On the **Snapshots** tab, select the right snapshot, then **Revert**. Start the VM if it's off, and let the owner test it. **The snapshot is still there.** Remove it too.

## Step 4: The change worked: remove it

!!! danger "Remove one snapshot at a time"
    Don't delete in bulk. Make sure that no backup job uses the snapshot, and check free space: removing also needs space. If the datastore is nearly full, get help first.

Select the snapshot, then **Delete**. This keeps the current state of the VM. You can't undo it. The PowerCLI steps are in [remove one snapshot](../../products/powercli/operations/procedures.md#remove-one-snapshot).

Large snapshots take a long time and slow the VM down. **Don't cancel or reboot.** Watch the task.

## Verify

- [ ] The **Snapshots** tab is empty
- [ ] `ConsolidationNeeded` is `False`
- [ ] The app owner says that the VM is fine

## Problems

| Problem | Do this |
|---|---|
| Can't take a snapshot | Check free space, and the unsupported disks above |
| Quiesce fails | Check VMware Tools. Ask the app owner before you go on without it |
| *Consolidation is required* | Check space and backup jobs, then select **Consolidate** on the same tab |
| VM is slow with a snapshot | Plan the removal with the owner. Removing also adds load, so choose a quiet time |
| Old snapshots | [Snapshot Cleanup](snapshot-cleanup.md) |

Source: "Using Snapshots To Manage Virtual Machines" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## See also

- [Snapshot Cleanup](snapshot-cleanup.md)
- [Snapshot quick reference](../../reference/quick-reference/snapshot-quick-reference.md)
- [Scenario: consolidation required](../../topics/scenarios/vm-snapshot-consolidation-required.md)
