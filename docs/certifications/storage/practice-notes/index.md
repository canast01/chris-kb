---
tags:
  - certifications
description: "Storage practice notes: RAID levels, thin and thick disks, deduplication and compression, replication types, snapshots and clones."
---
# Storage Practice Notes

<div class="kb-summary">
The basics that every storage exam asks about.

*Applies to: Storage certifications, checked on 2026-12-31*
</div>

## RAID

| RAID | Least disks | Can lose | Lost space | Good for |
|---|---|---|---|---|
| 0 | 2 | Nothing | None | Data you can lose |
| 1 | 2 | 1 disk | Half | System disks |
| 5 | 3 | 1 disk | 1 disk | Mostly reading |
| 6 | 4 | 2 disks | 2 disks | Large disks |
| 10 | 4 | 1 disk in each pair | Half | Databases |

- **RAID is not a backup.** It doesn't help against deleted files or ransomware.
- **Large disks need RAID 6 or better.** A rebuild takes long, and with RAID 5 a second broken disk means lost data.
- A small write costs about 2 disk operations in RAID 10, 4 in RAID 5 and 6 in RAID 6.
- NetApp uses RAID-DP (can lose 2 disks) and RAID-TEC (can lose 3).

## Thin or thick

| VMware disk | Space | Zeros are written |
|---|---|---|
| Thin | Grows with the data | At first write |
| Thick, lazy zeroed | All taken at once | At first write |
| Thick, eager zeroed | All taken at once | When you create it |

With **thin**, you can promise more space than you have. Then you must watch the real space. When the storage is full, writing VMs stop.

## Deduplication or compression

- **Deduplication** stores the same block only once. Good for many similar VMs.
- **Compression** makes each block smaller. Good for databases and text.
- **Encrypted data** gains almost nothing from either.
- **Inline** means before writing, **post-process** means later.

## Replication

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "Server writes"
a: "Storage A"
b: "Storage B"
h -> a: "1. write"
a -> b: "2. copy"
b -> a: "3. done"
a -> h: "4. done (synchronous)"
```

| Type | Server waits for the copy | You can lose |
|---|---|---|
| Synchronous | Yes | Nothing |
| Asynchronous | No | The last seconds or minutes |
| With snapshots | No | Everything since the last snapshot |

Light needs about 1 ms for 100 km there and back in fibre. **Synchronous replication adds at least this time to every write.**

## Snapshot or clone

| | Snapshot | Full copy |
|---|---|---|
| Ready | At once | After all data is copied |
| Space | Only changes | All |
| Works if the original is lost | **No** | Yes |

- *Copy-on-write* copies the old block before a change. *Redirect-on-write* writes the change to a new place, which is faster.
- A **thin clone**, such as NetApp FlexClone, is ready at once but still needs its snapshot.

## Test yourself

- [ ] Say for RAID 5, 6 and 10 how many disks can fail
- [ ] Explain why a snapshot on the same system is not a backup
- [ ] Explain why synchronous replication has a distance limit
- [ ] Explain what happens when a thin pool is full

## See also

- [Storage weak areas](../weak-areas/index.md)
- [SAN practice notes](../../san/practice-notes/index.md)
