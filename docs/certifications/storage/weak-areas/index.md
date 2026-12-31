---
tags:
  - certifications
description: "Storage certification weak areas: IOPS and throughput, RPO and RTO, multipathing, LUN masking and zoning, HA and disaster recovery."
---
# Storage Weak Areas

<div class="kb-summary">
Pairs that look the same in a question, and how to tell them apart.

*Applies to: Storage certifications, checked on 2026-12-31*
</div>

## IOPS, throughput, latency

| Word | Means | Matters for |
|---|---|---|
| IOPS | How many operations per second | Databases |
| Throughput | How much data per second | Backups, video |
| Latency | How long one operation takes | What users feel |

**Throughput = IOPS × block size.** 10,000 IOPS with 8 KB are about 80 MB/s. With 64 KB they are 640 MB/s.

## RPO or RTO

- **RPO:** how much data you may lose. It depends on how often you copy.
- **RTO:** how long until it works again. It depends on how fast you can switch or restore.

## HA, disaster recovery, backup

| | Protects against | Doesn't protect against |
|---|---|---|
| HA (two controllers) | A broken controller | A lost site, deleted data |
| Replication | A lost site | Deleted data. **The copy deletes it too** |
| Snapshot | Deleted or changed files | A lost system |
| Backup on another system | All of these | It is the slowest way back |

## Zoning or masking

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Server"
z: "Zoning on the switch:\nwho may talk to whom"
m: "Masking on the storage:\nwho may see which LUN"
l: "LUN"
s -> z -> m -> l
```

A server needs **both**. If it logs in but sees no disk, look at masking. If it doesn't log in, look at cabling and zoning.

## Multipathing

- **Active/active:** all paths are equally good.
- **ALUA:** some paths are better (*optimized*). The host should use those first.
- One server needs at least **two paths over two switches (fabrics)**.
- Without multipath software, the server sees the same disk several times.

## Usable or effective space

- **Raw:** all disks added up.
- **Usable:** after RAID and spares.
- **Effective:** after deduplication and compression. **It is an estimate** and depends on your data.

## My weak areas

| Topic | What I got wrong | Right answer |
|---|---|---|
| | | |

## See also

- [Storage practice notes](../practice-notes/index.md)
- [SAN zoning](../../san/zoning/index.md)
