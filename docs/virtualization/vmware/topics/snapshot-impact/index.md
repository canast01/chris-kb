---
tags:
  - vmware
description: "What a VMware snapshot does to speed and space, Broadcom limits, how to find old ones and delete them safely, and what to do when it hangs."
---
# Snapshot Performance Impact

<div class="kb-summary">
Useful for a few hours, a problem after a few days.

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Original disk\nis no longer changed"
b: "New data goes to\nan extra file"
c: "The file grows,\nreads take longer"
d: "Delete: ESXi writes\nall back"
a -> b -> c -> d
```

## Rules from Broadcom

| | |
|---|---|
| Age | **72 hours** at most |
| Number | 2 or 3 in a chain. 32 is the limit |
| Backup? | **No.** Without the original disk a snapshot is worth nothing |
| Make the disk larger | **Never** while there is a snapshot |
| Delete | Never cancel it: that can damage data |

How much slower a VM gets depends on its load and storage. There is no fixed percentage. vSAN ESA and vVols use another method, which costs much less.

## Find

```powershell
# all, oldest first
Get-VM | Get-Snapshot | Sort-Object Created |
  Select-Object VM, Name, Created, @{N='GB';E={[math]::Round($_.SizeGB,1)}}

# extra files without a visible snapshot
Get-VM | Where-Object { $_.ExtensionData.Runtime.ConsolidationNeeded } | Select-Object Name
```

Backup programs make snapshots too, and sometimes leave one behind.

## Delete safely

1. **Ask the owner.** Somebody may still need it.
2. **Is there room?** Nearly full datastore: make room first.
3. **Choose a quiet time.** Writing back causes load.
4. No backup of this VM may be running.
5. Delete one:

```powershell
$s = @(Get-Snapshot -VM '<vm>' -Name '<snapshot>')
$s | Select-Object VM, Name, Created      # is it the right one?
if ($s.Count -eq 1) { Remove-Snapshot -Snapshot $s[0] -Confirm:$true } else { "Found $($s.Count), deleted nothing" }
```

**The VM may stop for a moment at the end.** With large snapshots or slow storage this can be long enough to notice. Databases and clusters are sensitive, so tell their owners.

## Problems

| You see | Do |
|---|---|
| Stays at 99% | **Wait.** With large files it takes hours. Look if the disk is still working |
| "Consolidation is needed" | *Snapshots > Consolidate* on the VM, at a quiet time |
| "File is locked" | Often a backup server still holds the disk. Release it there |
| Datastore is full | Don't delete files by hand. Make room, then delete the snapshot |

Sources: [best practices](https://knowledge.broadcom.com/external/article/318825), [VM stops while deleting](https://knowledge.broadcom.com/external/article/323397), [stays at 99%](https://knowledge.broadcom.com/external/article/341355), [consolidate](https://knowledge.broadcom.com/external/article/316575)

## See also

- [Storage latency](../storage-latency-troubleshooting/index.md)
- [Gotchas](../../reference/gotchas/index.md)
