---
tags:
  - architecture
  - commvault
description: "Rules for a good Commvault design: server sizes from the 11.44 guide, deduplication, copies, plans, retention and names."
---
# Commvault — Design Standards

<div class="kb-summary">
Sizes from Commvault's guide, and our rules for copies, plans and names.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
w: "Servers\nand machines"
a: "Copy 1\nfast disk, same site"
b: "Copy 2\nother site or cloud,\nlocked"
t: "Restore test\nevery month"
w -> a -> b
a -> t
b -> t
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


## Copies

**3-2-1-1-0:** three copies, on two kinds of storage, one in another place, one that nobody can delete, and zero errors in the restore test.

- The original data is the first copy
- **Copy 1:** disk near the servers, for fast restores
- **Copy 2:** another site or a cloud, with [Storage lock](../../security/hardening/index.md#locked-copies)

Don't use archive storage, such as S3 Glacier, for copy 1.

## Size of the CommServe

From [Commvault's hardware guide](https://documentation.commvault.com/11.44/commcell-console/hardware_specifications_for_commserve_server.html):

| Size | Up to: servers / VMs / laptops | CPU cores | Memory | Disk for software and database |
|---|---|---|---|---|
| Small | 25 / 100 / 200 | 4 | 24 GB | 100 GB |
| Medium | 500 / 1,000 / 5,000 | 8 | 32 GB | 200 GB |
| Large | 2,500 / 5,000 / 10,000 | 12 | 64 GB | 300 GB SSD |
| Extra large | 10,000 / 20,000 / 50,000 | 16 | 128 GB | 500 GB SSD |

The processor needs **AVX**.

## MediaAgents and Deduplication

From the [guide for deduplication](https://documentation.commvault.com/11.44/software/hardware_specifications_for_deduplication_mode.html):

- One extra large MediaAgent takes up to **650 TB** on the storage. So 1 PB needs two
- Plan about **1 %** of the storage size for metadata. Take more for many small files
- No self-encrypting NVMe drives for the DDB or the index
- Partitions, when you create disk storage: 2 with one MediaAgent, 4 with two, 6 with three to six
- **All MediaAgents of one DDB must run the same release**

Add one MediaAgent more than you need. Then you can restart one during the day.

## Plans

- Make **three or four plans**, not one for each team. Name them after the need, not after the technology
- A plan with a second copy is the normal case. One without it is the exception
- Use rules or tags to put virtual machines into a VM group. Then a new machine is protected without extra work
- **Keep placeholder machines of Site Recovery Manager out**

An example. Agree on the numbers with the owners of the data:

| Plan | Backup every | Copy 1 | Copy 2 |
|---|---|---|---|
| `critical` | 4 hours | 30 days | 90 days, locked |
| `standard` | 24 hours | 30 days | 30 days, locked |
| `test` | 24 hours | 7 days | none |

!!! warning "Locked copies need more space"
    A lock can't be made shorter. Start with a short time on a test bucket, look at the cost, then decide.

## Backup Window

- Backups run all day unless you set a [blackout window](https://documentation.commvault.com/11.44/software/creating_blackout_window.html)
- Don't plan big jobs at 12:00. The cleaning job runs then
- Copies to the second site need time too. Measure whether the network can finish them each day

## Names

Short, lower case, always the same order:

| What | Pattern | Example |
|---|---|---|
| MediaAgent | `<site>-ma<number>` | `ath-ma01` |
| Access node | `<site>-an<number>` | `ath-an01` |
| Storage | `<site>-<kind>-<number>` | `ath-disk-01` |
| VM group | `<site>-<plan>` | `ath-critical` |

## See also

- [Plans](../../operations/plans/index.md)
- [How It Works](../how-it-works/index.md)
- [Hardening](../../security/hardening/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
