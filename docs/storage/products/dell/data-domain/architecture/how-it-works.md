---
tags:
  - architecture
  - dell
description: "How Dell PowerProtect Data Domain removes duplicate data, stores backups and copies them to another system."
---
# Data Domain — How It Works

<div class="kb-summary">
How Data Domain removes duplicate data, stores backups and copies them elsewhere.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — How It Works](../../../../../assets/storage-dell-data-domain-architecture-how-it-works.svg)

## Overview

Data Domain is a storage system made for backups. It removes duplicate data **while the backup is being written**, so the same data is stored only once.

```d2
direction: down

b: "Backup servers" {shape: rectangle}
dd: "Data Domain\nremoves duplicates and compresses" {shape: cylinder}
r: "Second Data Domain\ncopy at another site" {shape: cylinder}
c: "Cloud Tier\nobject storage" {shape: cylinder}

b -> dd: "DD Boost, NFS, SMB or tape library"
dd -> r: "replication"
dd -> c: "older data"
```

## Main parts

| Part | What it does |
|---|---|
| DD OS | The operating system |
| DD Boost | Lets the backup server find duplicates first, so it sends only new data |
| MTree | A separate area for backups, under `/data/col1/`. Limits, retention lock and replication can be set for each one |
| Storage unit | What backup software uses with DD Boost. Each one is stored in an MTree |
| Replication | Copies backups to another Data Domain |
| Active Tier and Cloud Tier | Local disks for recent backups, and object storage for older ones |
| Virtual tape library (VTL) | Looks like a tape library to older backup software |
| Cleaning | Frees the space used by deleted or expired backups. **It can make a mistaken delete permanent** |

## What to expect

- **Space savings depend on your data.** Repeated full backups save the most. Encrypted or already compressed data saves very little. Use Dell's sizing tool, not a fixed ratio
- **Deleting a backup doesn't free space straight away.** Cleaning does that later
- **Not every setup has a standby controller.** Ask Dell whether your model supports high availability. Replication to a second system isn't the same thing

The speeds, savings and list of high-availability models that were here had no source, so they were removed.

---

## See also

- [Data Domain — Design Standards](../design-standards/)
- [Data Domain — Integrations](../integrations/)
- [Data Domain — Ports](../ports/)
