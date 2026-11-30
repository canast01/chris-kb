---
tags:
  - dell
  - operations
description: "How to protect PowerStore data, check the Recycle Bin, and restore without losing newer changes."
---
# PowerStore — Backup & Restore

<div class="kb-summary">
How to protect PowerStore data, check the Recycle Bin, and restore without losing newer changes.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Agree recovery targets with app owners" {shape: rectangle}
s2: "Keep snapshots and a separate backup" {shape: rectangle}
s3: "Test restoring the app" {shape: rectangle}
s4: "Check the source, target and hosts" {shape: rectangle}
s5: "Get approval before replacing data" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Command details come from Dell's **PowerStore CLI Reference Guide 5.x (Rev. A14)** and **CLI
User Guide 5.x (Rev. A11)**, available from the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general
safety advice. Check the guides for your version. Nothing here was run on a real array.

!!! danger "Snapshots on the same array aren't enough"
    You could lose them if you lose the array, and **deleting a volume deletes its
    snapshots**. Keep a protected backup **on another system**, and test restoring it.

## Plan What You Need to Recover

| Protection | What it can help with | What it doesn't replace |
|---|---|---|
| **Snapshot** | Going back to an earlier copy on the same array | A backup on another system |
| **Replication** | Moving to another array | A backup, because bad changes can be copied too |
| **Metro** | Keeping storage available during some failures | A backup, or checking which site has the right data |
| **Separate backup** | Deletion, bad data, or losing an array, **if it's protected and tested** | Checking that the whole app works |

1. Ask each app owner how much data they can lose and how long the app can be down.
2. Use a backup method the app supports. If it uses several volumes, they may need to be
   protected **together and in write order**.
3. Protect backups so that one compromised account **can't delete every copy**.
4. Record when each copy expires. Check backup failures and the age of the latest copy.
5. Test restoring the **whole app** away from production, and measure how long it takes.
   **Don't promise zero data loss or a fixed recovery time.**

## Recycle Bin

In PowerStoreOS 3.5 and later, the Recycle Bin can hold deleted **volumes and volume
groups**. **Single snapshots don't go there.**

!!! danger "The Recycle Bin can be set to keep nothing"
    It can keep items for **0 to 30 days**. **With 0, they expire immediately.** Deleting a
    volume with `-immediate` skips the Recycle Bin. Deleting an item from the bin, or
    emptying it, is **permanent**.

These commands only show information. Replace `<switches>` with your approved connection
options, **including `-d <array>`**:

```text
pstcli <switches> recycle_bin_config show
pstcli <switches> recycle_bin show -all
```

`-all` shows up to 2,000 items, so check whether there are more.

**If something was deleted by mistake:**

1. **Stop making changes.** Don't empty the bin or create something with the same name.
   Check when the item will expire, and contact Dell Support **straight away**.
2. Check its exact ID, name, type, size and owner. Agree how to keep hosts away from it.
3. Check your separate backup too. Don't assume the bin has everything you need.
4. Get approval, then recover it using the guide for your version.
5. Check its data, snapshots, hosts, group, protection and replication before anyone uses
   it.

## Back Up with Other Software

Use the guides from Dell and your backup vendor for your **exact versions**.

- Check whether it uses PowerStore snapshots, the host or VMware, and that the app supports
  that method.
- Give its account **only the access it needs**. Don't copy role names from old pages.
- Keep certificate checks on, and store passwords in an approved vault.
- Find out who removes temporary snapshots. Don't delete them by hand, because a backup
  could still be using them.
- A successful job **doesn't prove** that the app can be restored. Test it.

## Restore Data

1. Stop more damage, but **keep the evidence and every recovery copy**. If it could be an
   attack, involve your security team before you restore.
2. Choose the copy with the app owner. Check its time, data and that it's safe to use.
3. If you can, restore to a **separate place** first. Don't connect it to production, users
   or outside services.
4. Follow the app's guide and check its data. **Don't use database recovery commands from
   old pages.** Some permanently change the database's recovery history.
5. If you need to replace live data, follow every [restore
   check](procedures.md#restore-or-refresh-a-volume) and get final approval.
6. Check the app, hosts, protection and replication before users return. Keep the older
   copies until the owner agrees they're no longer needed.

For file systems, follow Dell's guide. **A whole file system restore can replace other
users' newer files**, so restore only the missing files to a separate folder if you can.

## Keep Configuration Records

Keep a protected record of volume IDs and WWNs, host access, protection, replication,
networks and owners. **Records aren't a data backup.** Don't assume that a configuration
export can rebuild the array. Check its limits in Dell's guide.

## Verify

- Protected backups exist **on another system**, and a recent test restored the **whole
  app**
- You know how long the Recycle Bin keeps items, and it isn't your only recovery plan
- Every expected volume and file system is protected, with recent copies
- App owners agree with the measured recovery time and possible data loss

---

## See also

- [Powerstore — Procedures](../procedures/)
- [Powerstore — Health Checks](../health-checks/)
- [Powerstore — Common Issues](../../troubleshooting/common-issues/)
