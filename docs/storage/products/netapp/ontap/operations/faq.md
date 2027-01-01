---
tags:
  - netapp-ontap
  - faq
  - operations
description: "Short answers about ONTAP: versions, thin volumes, full local tiers, snapshots, upgrades and slow storage."
---
# NetApp ONTAP — Frequently Asked Questions

<div class="kb-summary">
Short answers, with links to the steps.

*Applies to: ONTAP 9*
</div>

## Versions

**Q: Which version should I use?**
The newest patch of a version that your hardware and servers support. The newest is 9.20.1 (November 2026). See [the dates and steps](install-upgrade.md#which-steps-are-allowed).

**Q: How do I see my version?**
`version`, or `cluster image show` for each node.

**Q: Does an upgrade stop the service?**
Not with two or more nodes. There are short pauses. With a single node, yes. [Upgrade](install-upgrade.md)

## Space

**Q: Are volumes thin or thick?**
On all-flash systems, new volumes are **thin** (`-space-guarantee none`). On others, they're thick (`volume`). You can choose for each volume.

**Q: What happens when a local tier is full?**
Writes to thin volumes **fail**, even if the volume itself has room. Act early. [A local tier is full](../troubleshooting/common-issues.md#a-local-tier-aggregate-is-full)

**Q: Why is space still used after I deleted files?**
The snapshots still hold them. The space comes back when the last snapshot with those files is gone.

**Q: How much does deduplication save?**
It depends on your data. Look at your own numbers: `storage aggregate show-efficiency`.

## Data

**Q: Is a snapshot a backup?**
No. It's on the same disks. [What protects from what](backup-restore.md)

**Q: Can I get one file back?**
Yes, from the hidden folder `.snapshot`, or *Previous Versions* in Windows. [Get one file back](backup-restore.md#get-one-file-back)

**Q: Can I move a volume while it's in use?**
Yes, inside the cluster. [Move a volume](procedures.md#move-a-volume)

## Trouble

**Q: A new NFS client gets "access denied". Why?**
Most often the export policy. The policy `default` has no rules at first. Test it with [check-access](procedures.md#nfs-let-a-server-in).

**Q: Storage is slow. Where do I start?**
With `qos statistics volume latency show`. It shows in which part the time is lost. [Storage is slow](../troubleshooting/common-issues.md#storage-is-slow)

**Q: What are LIF, SVM and aggregate?**
A **LIF** is an address that can move between ports. An **SVM** is a storage server inside the cluster. An **aggregate** is a group of disks, and is now called a *local tier*.

## See also

- [Procedures](procedures.md)
- [Health Checks](health-checks.md)
- [Troubleshooting](../troubleshooting/index.md)
