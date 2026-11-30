---
tags:
  - dell
  - operations
description: "How to protect SRDF/S data and recover without overwriting the right copy."
---
# SRDF/S — Backup & Restore

<div class="kb-summary">
How to protect SRDF/S data and recover without overwriting the right copy.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Find the copy with the right data" {shape: rectangle}
s2: "Protect a consistent R2 copy" {shape: rectangle}
s3: "Restore away from production" {shape: rectangle}
s4: "Check the whole app" {shape: rectangle}
s5: "Check protection before users return" {shape: rectangle}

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

!!! danger "R2 isn't a backup"
    SRDF/S also copies deleted, damaged or encrypted data. Keep a separate, protected backup,
    and test restoring the **whole app**.

## Protect R2

Protect a **consistent R2 copy before any resync**. Also do it **before you repair a link**,
in case copying starts automatically. While data is being copied, **R2 might not be
consistent**. Follow the [steps to protect
R2](../../srdf-a/operations/backup-restore.md#protect-r2-before-a-resync) and Dell's guide for your
SRDF/S setup.

## Recover Data

1. Protect **every copy**. If it might be an attack, involve your security team.
2. Find out which copy is right, how old it is, and what could be lost.
3. Restore to a separate place if you can, **away from production**. Then check the whole app.
4. If you need an SRDF action, use the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change). There are **no restore commands to copy here**.
5. Before users return, check the data, host access, replication and backups.

## Keep Recovery Records

Keep a protected record of every array, group, pair, host, role, mode and automatic setting.
Make sure people can get it if either site is down. **It isn't a data backup.**

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — Health Checks](../health-checks/)
- [Srdf S — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
