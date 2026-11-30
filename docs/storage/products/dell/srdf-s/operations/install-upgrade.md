---
tags:
  - dell
  - operations
description: "What to check before you upgrade arrays, Solutions Enabler or links that use SRDF/S."
---
# SRDF/S — Install & Upgrade

<div class="kb-summary">
What to check before you upgrade arrays, Solutions Enabler or links that use SRDF/S.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check the whole upgrade path" {shape: rectangle}
s2: "Check every pair and link setting" {shape: rectangle}
s3: "Protect R2 and a backup" {shape: rectangle}
s4: "Follow one approved step" {shape: rectangle}
s5: "Check both arrays and the apps" {shape: rectangle}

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

!!! danger "Don't suspend SRDF/S or change its mode just because of an upgrade"
    If R1 keeps changing while replication is suspended, R2 falls behind. Async and adaptive
    copy modes can also leave R2 behind. Follow Dell's guide for your **exact upgrade
    path**.

1. Check that **every version works together at each step**, on both arrays and all
   management, host and recovery systems.
2. Check every pair and host path. Check consistency protection, **autolink recovery, domino
   mode and link limbo**.
3. Protect R2 and a separate backup. Agree who decides which copy is right, and when you'll
   stop.
4. Follow Dell's order, and check **both arrays and the apps** after each step.
5. If a check or path fails, stop and contact Dell Support. **Don't resume, resync or change
   modes to clear the problem.** Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — Health Checks](../health-checks/)
- [Srdf S — Deploy](../../deploy/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
