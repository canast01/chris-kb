---
tags:
  - architecture
  - dell
description: "How to design PowerStore for your real needs, failures and growth without relying on fixed numbers."
---
# PowerStore — Standards

<div class="kb-summary">
How to design PowerStore for your real needs, failures and growth without relying on fixed numbers.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
</div>

```d2
direction: down

s1: "Agree what each app needs" {shape: rectangle}
s2: "Check the exact model and version" {shape: rectangle}
s3: "Design for failures and growth" {shape: rectangle}
s4: "Plan access, encryption and recovery" {shape: rectangle}
s5: "Test the design before production" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Product details come from Dell's **5.x CLI guides**, the **4.3.0.0 release notes** and the
[PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213). Get the guides for your model and version from the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Nothing here was run on a real array.

## Agree the Requirements

1. Ask each app owner how much data they can afford to lose (RPO), and how long the app can
   be down (RTO).
2. Record performance, capacity, growth, security and legal needs.
3. Check what other systems the app needs, and the order to recover them.
4. Agree how you'll **test** each need. A setting alone doesn't prove it's met.

## Choose a Model and Version

| Models | What to know |
|---|---|
| **T** | Use the [T and Q upgrade paths](../operations/install-upgrade.md#t-and-q-models) |
| **Q** | Need PowerStoreOS **4.0 or later** |
| **X** | **Don't support PowerStoreOS 3.5 or later**. Use the [X upgrade paths](../operations/install-upgrade.md#x-models) |

For **newer models**, use the Info Hub. Don't assume that models with similar names have the
same features or limits. **Don't use the 500X model from old pages.** It isn't in the
matrix.

Choose a supported version from the live matrix. The newest isn't always the recommended
one. **Don't use 4.5.** It isn't in the matrix. Check that the **whole setup** works
together, including hosts, multipath, switches, VMware, backups, replication and drives.

## Plan Performance and Capacity

- Use measurements from your real apps, including busy times. Size it with **Dell's
  tools**, not drive or RAID examples from old pages.
- Plan for a node, drive, path or site failure, and for rebuilds.
- Treat data reduction as an **estimate**. Check it against real use, and plan for less.
- Include snapshots, replication, growth and the time it takes to add space.
- Choose warning levels from how fast space is used and how long it takes to add more. **An
  alert is no use if there's no time to act.**

## Design Host Access

1. Use redundant networks or Fibre Channel fabrics, with paths to **both nodes**.
2. Use the PowerStore host guide **and** the operating system's guide for your exact
   versions.
3. **Don't copy multipath, queue or timeout settings from old pages.** The wrong settings
   can affect how a host handles a failure.
4. Only let hosts share a volume if their file system or cluster software supports it.
5. Test path and node failures with an approved plan. Use a test host and volume **with no
   data you need**.

## Design Protection

- Keep a protected backup **on another system**, and test restoring the whole app.
- If an app uses several volumes, protect them together using a method it supports.
- Use supported [replication settings](../operations/procedures.md#set-up-replication).
  There's **no 4-hour RPO choice** in the 5.x CLI.
- For Metro, plan for the witness, network, host and site to fail. Agree how to **block the
  other site**.
- Check the [Recycle Bin](../operations/backup-restore.md#recycle-bin), key recovery and
  emergency access.

## Plan a Data Move

The 5.x CLI guide includes import resources for **Unity, VNX, Storage Center and VMAX**.
That **doesn't mean every model, version or setup is supported**. Use Dell's import guide
and compatibility information.

1. Check the source, target, hosts, replication and app support.
2. Make sure a separate backup can be restored. Agree when you'll stop and how to go back.
3. Test with data you don't need. Plan the cutover, and how to **stop writes to the old
   copy**.
4. Check the whole app before users return. Keep the old copy safe until the owner agrees
   it isn't needed.

**Don't use `dd` as a shortcut.** If you choose the wrong disk, it can overwrite live data.

## Use Clear Names

Use names that show the site, app and purpose, such as `lon-prod-orders-data-01`. Don't put
secrets in names. **A name doesn't prove it's the right item**, so check its ID, WWN, hosts
and owner too.

## Verify

- The owners have approved measured results for performance, recovery and growth
- The **whole setup** is supported for the exact models and versions
- Tests have covered path, node and site failures where needed
- Backup, key recovery and emergency access work
- The records match the real setup

---

## See also

- [Powerstore — How It Works](../how-it-works/)
- [Powerstore — Integrations](../integrations/)
- [Powerstore — Deploy](../../deploy/)
