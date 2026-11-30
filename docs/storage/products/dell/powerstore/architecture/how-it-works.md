---
tags:
  - architecture
  - dell
description: "How PowerStore nodes, appliances, snapshots, replication and Metro work, and what they cannot protect you from."
---
# PowerStore — How It Works

<div class="kb-summary">
How PowerStore nodes, appliances, snapshots, replication and Metro work, and what they cannot protect you from.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
</div>

```d2
direction: down

s1: "Hosts use more than one path" {shape: rectangle}
s2: "Two nodes in each appliance serve data" {shape: rectangle}
s3: "Volumes and files are stored on the appliance" {shape: rectangle}
s4: "Snapshots and replication make more copies" {shape: rectangle}
s5: "A separate backup protects against bigger losses" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Product details come from Dell's **5.x CLI guides**, the **4.3.0.0 release notes** and the
[PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213). Get the guides for your model and version from the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Nothing here was run on a real array.

## Main Parts

| Part | What it does |
|---|---|
| **Node** | Runs PowerStoreOS and serves storage. An appliance has two |
| **Appliance** | Has two nodes and the storage they use. Dell describes it as active/active |
| **Cluster** | One or more appliances managed together. The 4.3 notes say **up to four**, but check your model |
| **Volume** | Block storage that you attach to a host or host group |
| **NAS server and file system** | Share files with NFS or SMB, if your model supports it |
| **PowerStore Manager, `pstcli` and REST API** | Ways to manage the array. **Check which array you're using** |

**One appliance can't replace another if it fails.** Being in the same cluster doesn't mean
each volume has a copy on another appliance.

## Models

| Models | What to know |
|---|---|
| **T** | Use the [T and Q upgrade paths](../operations/install-upgrade.md#t-and-q-models) |
| **Q** | Need PowerStoreOS **4.0 or later** |
| **X** | **Don't support PowerStoreOS 3.5 or later**. Use the [X upgrade paths](../operations/install-upgrade.md#x-models) |

For **newer models**, use the Info Hub. Don't assume that models with similar names have the
same features or limits. **Don't use the 500X model from old pages.** It isn't in the
matrix.

## Host Paths

Each host needs working paths to **both nodes**. If it doesn't, a node restart could cut
off its storage. Follow the host and multipath guides, and check **every path**. Seeing a
disk doesn't prove that all its paths work.

## Data Reduction

The 4.3 notes list inline compression and deduplication. How much space they save **depends
on your data**. Encrypted or compressed data may save little. **Don't plan for a fixed
saving.** Check what you really use, and leave room for growth and unexpected changes.

## Copies and Recovery

| Feature | What it can't do |
|---|---|
| **Snapshot** | Replace a separate backup. Deleting a volume **also deletes its snapshots** |
| **Asynchronous replication** | Guarantee the latest changes. Check the age of the copy |
| **Synchronous replication or Metro** | Stop bad changes, or protect you if the **wrong copy** is used |
| **Recycle Bin** | Replace a backup. It can be set to **keep nothing** |

Keep a tested backup **on another system**. See
[backup and restore](../operations/backup-restore.md).

## Metro

Metro uses two arrays and can use a **witness**. If both sites can write after a failure,
their data can split. **Block the other site before you promote one.** Don't promise zero
data loss. Follow [Metro failures](../operations/procedures.md#metro-failures).

Metro's last sync time only updates during **asynchronous copy phases**. Check its state
and data transfer state too.

---

## See also

- [Powerstore — Design Standards](../design-standards/)
- [Powerstore — Integrations](../integrations/)
- [Powerstore — Deploy](../../deploy/)
