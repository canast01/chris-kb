---
tags:
  - dell-powerstore
  - faq
  - operations
description: "Answers to common PowerStore questions about versions, upgrades, deletion, replication and recovery."
---
# Dell PowerStore — Frequently Asked Questions

<div class="kb-summary">
Answers to common PowerStore questions about versions, upgrades, deletion, replication and recovery.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check the model and version" {shape: rectangle}
s2: "Find your question" {shape: rectangle}
s3: "Follow the linked steps" {shape: rectangle}
s4: "Get approval before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

Command details come from Dell's **PowerStore CLI Reference Guide 5.x (Rev. A14)** and **CLI
User Guide 5.x (Rev. A11)**, available from the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general
safety advice. Check the guides for your version. Nothing here was run on a real array.

## General

**Q: Which PowerStoreOS version is recommended?**

A: In Dell's 20 November 2026 [matrix](https://www.dell.com/support/kbdoc/en-us/000175213), it's **4.3.1.3 LTS2026** for T and Q models and
**3.2.1.6** for X models. Check the live matrix, because this can change. For newer models,
use the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos).

**Q: Can PowerStore X use 3.5 or later?**

A: **No.** Check the exact model and use the [X model upgrade
paths](install-upgrade.md#x-models).

## Configuration

**Q: Does a protection policy replace a backup?**

A: **No.** Snapshots on the same array won't help if you lose the array. Replication can
copy bad changes or deletions. Keep a backup **on another system** and test restoring it.

**Q: Does Metro mean I can't lose data?**

A: **No.** If both sites can write after a failure, or the wrong site is used, data can
still be lost. Follow the [Metro safety steps](procedures.md#metro-failures).

## Operations

**Q: Can I upgrade without affecting hosts?**

A: Don't assume so, even if it's called non-disruptive. Check that **every host** has
working paths to both nodes, and check replication and Metro. Follow the [upgrade
steps](install-upgrade.md).

**Q: How do I run a failover drill?**

A: For asynchronous replication, use a **failover test**, not a real failover. Follow the
[test steps](procedures.md#test-asynchronous-failover).

**Q: Which array will `pstcli` change?**

A: The one named with `-d`. Without it, the command goes to the saved default array, or to
your own computer if there isn't one. **Always include `-d`.**

## Troubleshooting

**Q: A node is in service mode. Should I restart it?**

A: **No.** Check the alerts and make sure hosts can still reach their storage. Contact Dell
Support before you restart or change anything.

**Q: A health check returned nothing. Is everything OK?**

A: **No.** It could have failed or left something out. Use the
[health checks](health-checks.md).

## Backup and Recovery

**Q: Can I recover a volume's snapshots after I delete the volume?**

A: **Don't count on it. Deleting a volume deletes its snapshots too.** Stop making changes
and contact Dell Support. Check the [Recycle Bin](backup-restore.md#recycle-bin) and your
separate backup.

**Q: Can I recover one deleted snapshot from the Recycle Bin?**

A: **No.** Deleting one snapshot is immediate and permanent.

---

## See Also

- [Dell PowerStore Operations](index.md)
- [Dell PowerStore Troubleshooting](../../../../troubleshooting/index.md)
