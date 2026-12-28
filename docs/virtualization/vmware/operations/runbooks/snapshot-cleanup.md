---
tags:
  - operations
description: "How to find old VM snapshots, check who needs them, and remove them one at a time."
---
# VM Snapshot Cleanup Runbook

<div class="kb-summary">
Find old snapshots, ask who needs them, and remove them one at a time.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

l: "List old\nsnapshots"
o: "Ask the owner and\nthe backup team"
n: "Still needed?" {shape: diamond}
k: "Keep it, with\nan end date"
s: "Check space\nand load"
r: "Remove one"
c: "Check the VM"

l -> o -> n
n -> k: yes
n -> s: no
s -> r -> c
c -> s: next
```

## Before you begin

- **Access:** read access for the list, and *Remove Snapshot* permission to delete
- **Backup software** creates snapshots too. Find out which names it uses, and when it runs
- **Timing:** a quiet time, with an approved change. Removing adds storage load

## Step 1: List them

This only reads. Three days matches Broadcom's 72-hour advice ([KB 318825](https://knowledge.broadcom.com/external/article/318825)).

```powershell
Get-VM | Get-Snapshot | Where-Object Created -lt (Get-Date).AddDays(-3) |
  Select-Object VM, Name, Created, @{N='SizeGB';E={[math]::Round($_.SizeGB,1)}}, Description |
  Sort-Object Created | Export-Csv .\old-snapshots.csv -NoTypeInformation
```

Also find VMs with leftover snapshot files, which the list above can miss:

```powershell
Get-VM | Where-Object { $_.ExtensionData.Runtime.ConsolidationNeeded } | Select-Object Name, VMHost
```

## Step 2: Ask before you delete

**Old doesn't mean unused.** For each snapshot:

- [ ] The app owner doesn't need to go back
- [ ] No backup, replication or migration job is using it
- [ ] The datastore has enough free space. Removing needs some too

!!! danger "Get help first if"
    - the datastore is nearly full
    - the chain has many snapshots, or the snapshot is very large
    - the snapshot belongs to backup or replication software. Clean it up in **that** product

## Step 3: Remove one at a time

Use [the safe steps for one snapshot](../../products/powercli/operations/procedures.md#remove-one-snapshot). Start with a small one. Wait until the task is finished before the next, and don't cancel it.

## Step 4: Consolidate, if vSphere asks

Open the VM's **Snapshots** tab. If you see *Consolidation is required*, check space and backup jobs, then select **Consolidate**.

## Stop it from coming back

- Every snapshot gets an owner and a removal date in its description
- Run the list each week, and send it to the owners
- vSphere 8 can delete on a schedule: VM → **Configure → Scheduled Tasks → New Scheduled Task → Delete Snapshots**
- Add an alarm for snapshot size

## Verify

- [ ] The list is empty, or every entry has an owner and an end date
- [ ] No VM needs consolidation
- [ ] Free space went up
- [ ] The next backup of these VMs works

## See also

- [VM Snapshot Runbook](vm-snapshot.md)
- [Scenario: datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md)
- [Runbooks](index.md)
