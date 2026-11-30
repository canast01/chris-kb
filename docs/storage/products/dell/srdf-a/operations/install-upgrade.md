---
tags:
  - dell
  - operations
description: "What to check before you upgrade arrays, Solutions Enabler or networks that use SRDF/A."
---
# SRDF/A — Install & Upgrade

<div class="kb-summary">
What to check before you upgrade arrays, Solutions Enabler or networks that use SRDF/A.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check the whole upgrade path" {shape: rectangle}
s2: "Check every pair and host path" {shape: rectangle}
s3: "Protect recovery copies" {shape: rectangle}
s4: "Get approval and follow one step" {shape: rectangle}
s5: "Check both arrays before the next step" {shape: rectangle}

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

For a new setup, use the [deploy page](../deploy/index.md).

!!! danger "Don't suspend replication just because an upgrade is planned"
    Suspending it means R2 gets further behind. Some changes don't need it, and others need
    special steps. Follow Dell's guide for your **exact upgrade path**.

## Prepare

1. Check that **every version works together at each step**, including both arrays,
   Solutions Enabler, Unisphere, hosts and recovery tools.
2. Check **every pair**, invalid tracks on both sides, links, cache, DSE and alerts.
3. Check every host's paths to its storage. Plan for a lost path or site.
4. Protect recovery copies and backups. Ask Dell if you need a protected R2 copy **before
   the upgrade**.
5. Get approval. Agree when you'll stop, how you'll recover, and who decides which copy is
   right.

## Upgrade

Follow Dell's order **one step at a time**. Check both arrays before you go on. If a pair,
path or check fails, stop and contact Dell Support. **Don't resume, resync, split, swap or
fail over to fix it.** If Dell's steps need a resync, protect R2 and check the copy direction
first.

---

## See also

- [Srdf A — Procedures](../procedures/)
- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — Deploy](../../deploy/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
