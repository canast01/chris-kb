---
tags:
  - reference
  - vmware
description: "Find old snapshots, delete them safely, and know what to do about consolidation warnings."
---
# Snapshot Quick Reference

<div class="kb-summary">
Snapshots are for hours, not weeks. Find the old ones, ask the owner, and delete them at a quiet time.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Old snapshot"
b: "Is a backup or\nchange using it?" {shape: diamond}
c: "Wait until\nit has finished"
d: "Does the owner\nstill need it?" {shape: diamond}
e: "Set an end date"
f: "Enough free space?" {shape: diamond}
g: "Free space first"
h: "Delete it at\na quiet time"

a -> b
b -> c: yes
b -> d: no
d -> e: yes
d -> f: no
f -> g: no
g -> f
f -> h: yes
```

## Broadcom's limits

- Don't keep one longer than **72 hours**
- Use only **2 to 3** in a chain. 32 is the most that is supported
- **A snapshot isn't a backup.** It needs the original disk (all from [KB 318825](https://knowledge.broadcom.com/external/article/318825))

## Find them

```powershell
Get-VM | Get-Snapshot | Sort-Object Created |
  Select-Object VM, Name, Created, @{N='GB';E={[math]::Round($_.SizeGB, 1)}}

# VMs that need consolidation. Snapshot tools may not show these files
Get-VM | Where-Object { $_.ExtensionData.Runtime.ConsolidationNeeded } |
  Select-Object Name
```

## Delete or go back?

| Button | What it does |
|---|---|
| **Delete** | Keeps the VM as it is **now**. Removes the way back |
| **Delete All** | The same, for all snapshots |
| **Revert** | Puts the VM back to the old state. **You lose everything since then** |

## Delete safely

1. Check with the owner, and check that no backup runs.
2. Check the free space on the datastore.
3. Right-click the VM → **Snapshots → Manage Snapshots**. Select it, and click **Delete**.
4. Wait. A big one can take hours, and the VM may be slow or pause for a moment. **Don't cancel it, and don't restart the host.**
5. Check that the snapshot is gone, and that there's no warning left.

!!! danger "Never delete snapshot files in the datastore browser"
    Files such as `-000001.vmdk` or `-delta.vmdk` hold live data. Deleting them can destroy the VM.

## Something is stuck

- **Consolidation needed:** see [Snapshot consolidation](../../topics/scenarios/vm-snapshot-consolidation-required.md)
- **Datastore is full:** see [Datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md)

## See also

- [Snapshot cleanup](../../operations/runbooks/snapshot-cleanup.md)
- [VM snapshot runbook](../../operations/runbooks/vm-snapshot.md)
