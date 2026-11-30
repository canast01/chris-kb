---
tags:
  - dell
  - operations
description: "How to protect SRDF/A data before a resync, and recover without overwriting the right copy."
---
# SRDF/A — Backup & Restore

<div class="kb-summary">
How to protect SRDF/A data before a resync, and recover without overwriting the right copy.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Find the copy with the right data" {shape: rectangle}
s2: "Protect a consistent R2 copy" {shape: rectangle}
s3: "Check every device and its time" {shape: rectangle}
s4: "Get approval before a resync" {shape: rectangle}
s5: "Keep the copy until the app is checked" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "SRDF/A doesn't replace a backup"
    It can copy deleted, damaged or encrypted data to R2. Keep a separate, protected backup,
    and test restoring the **whole app**.

## Protect R2 Before a Resync

While a resync is running, **R2 might not be consistent**. Dell recommends protecting a
consistent copy of R2 first.

1. With the app owner and Dell Support, check that R2 has **usable data**. Record how old
   it is.
2. Choose a supported method that protects **every device the app uses together**. Check
   that it has enough space and won't affect SRDF.
3. Check the source, target and copy direction. **Never use a target that has data you
   need.**
4. Get approval, then follow the guide for your version. Check that **every device** worked,
   and that all the copies are from the same point in time.
5. Keep the copy from being changed, expiring or being deleted. Don't use it up with a test.
   Test a separate copy of it if you can.
6. Don't start the resync until the owners have accepted the copy. Keep it until the
   **resync is complete and the app has been checked**.

Creating a copy **doesn't prove** that the app can be recovered.

## Recover Data

1. Protect **every copy**, and stop automatic cleanup safely.
2. Find out which copy is right, how old it is, and what could be lost. If it might be an
   attack, involve your security team.
3. Restore to a separate place if you can, **away from production**. Then check the whole
   app.
4. If you need an SRDF action, follow the [SRDF safety
   steps](procedures.md#before-any-srdf-change). There are **no restore commands to copy
   here**.
5. Before users return, check the data, hosts, replication and protection.

## Keep Recovery Records

Keep a protected record of every array, group, pair, role, device, host, setting and owner.
Make sure people can get it if either site is down. **It's not a data backup**, and it
doesn't prove which copy is right today.

---

## See also

- [Srdf A — Procedures](../procedures/)
- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
