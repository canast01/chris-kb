---
tags:
  - dell
  - operations
  - storage
  - unity
description: "Short answers about Dell Unity: versions, upgrades, snapshots, replication, full pools and backup."
---
# Dell Unity — Questions

<div class="kb-summary">
Short answers to common questions about Dell Unity, with links to the steps.

*Applies to: Dell Unity XT with OE 5.5*
</div>

## Versions

**Q: Which version should I run?**

**5.5.5.** Dell recommends it since December 2026. Before that it was 5.5.4. See the [release notes](../release-notes.md), and check Dell's list before you upgrade.

**Q: How do I see my version?**

In Unisphere: *Settings (the gear) → Software and Licenses → Software Upgrades*.

**Q: Can I still buy one?**

According to resellers, not the all-flash models. Service goes on for years. See [the overview](../../index.md).

## Daily Work

**Q: How do I upgrade without downtime?**

1. Run *Perform Health Checks* some days before, on the same page. Fix what it finds.
2. Check that **every host has paths to both storage processors**. They restart one after the other.
3. *Start Upgrade*, at a quiet time. File shares over SMB can stop for a moment.

Do you replicate? Then upgrade the backup site first. See [Install & Upgrade](install-upgrade.md).

**Q: How do I make a new LUN?**

*Storage → Block → LUNs → +*. See [Create a LUN](procedures.md#create-a-lun).

**Q: Are there snapshots by default?**

Don't count on it. Look at the *Snapshot Schedule* of each LUN and file system. See [Create a snapshot schedule](procedures.md#create-a-snapshot-schedule).

## Replication

**Q: What's the difference between asynchronous and synchronous?**

| | Asynchronous | Synchronous |
|---|---|---|
| Data you can lose | The last minutes | None, as long as both are in sync |
| Connection | Network | Fibre Channel, less than 10 ms there and back |
| Good for | Long distances | Two sites close to each other |

**MetroSync** is Dell's name for the synchronous kind for **files**. LUNs can also be copied synchronously. Every write waits for the other site, so distance costs speed. See [Dell's paper](https://www.dell.com/en-us/infohub/articles/dell-unity-replication-technologies).

## Problems

**Q: The pool is almost full. What now?**

Act quickly. At 100%, writes fail and hosts can lose their disks.

1. Delete old snapshots.
2. Move or delete data that nobody needs.
3. Add drives. See [Expand a pool](procedures.md#expand-a-pool).

Set the warning lower, so that you have time: *Storage → Pools → Edit → Usage → Capacity → Alert Threshold*. You can choose 50 to 84%.

**Q: It's slow. Where do I start?**

1. *System → Performance*: is it one LUN, one pool, or all of it?
2. Is one storage processor much busier than the other?
3. Do snapshots, replication or a rebuild run at the same time?
4. Do all hosts have all their paths?

## Backup

**Q: Can I back up the settings, and restore them?**

You can save them: *Service → Service Tasks → Save Configuration*. Do it after each big change, and store the file somewhere else.

**But you can't restore the file yourself.** Only Dell Support can work with it. So also write down your setup. Dell explains it in [this article](https://www.dell.com/support/kbdoc/en-us/000022810/dell-emc-unity-configuration-files-backup-best-practice).

**Q: Can I get back a single LUN from a snapshot?**

Yes, in two ways:

- **Restore:** the whole LUN goes back. **Everything written since then is lost**
- **Attach the snapshot to a host**, and copy only the files you need. This is safer

See [Restoring from a snapshot](backup-restore.md#restoring-from-a-snapshot).

**Q: Are snapshots a backup?**

No. They're on the same system. If it breaks, both are gone.

## See also

- [Dell Unity — Operations](index.md)
- [Dell Unity — Troubleshooting](../troubleshooting/index.md)
