---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "How to set up SRDF/S without copying data in the wrong direction."
---
# SRDF/S — Initial Deployment

<div class="kb-summary">
How to set up SRDF/S without copying data in the wrong direction.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check every device pair" {shape: rectangle}
s2: "Prove that R2 has no data you need" {shape: rectangle}
s3: "Check the copy direction" {shape: rectangle}
s4: "Get approval for the first copy" {shape: rectangle}
s5: "Check the mode, every pair and the app" {shape: rectangle}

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

!!! danger "The first copy can erase the data on its target"
    A normal full establish **copies R1 over R2**. Prove that R2 has no data you need. There
    are **no setup commands to copy here**. Follow Dell's guide for your exact setup, and the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

## 1. Plan

1. Check that the arrays, versions, licenses, devices, links and SRDF setup are supported
   **together**.
2. Test the delay for each app, then agree what happens when a link fails. Use the [design
   standards](../architecture/design-standards.md).
3. List **every device pair**. Check each array, ID, size, WWN, host, owner and copy
   direction.

## 2. Check That R2 Is Empty

Have the owner and a second person check **every R2 device**. Check its hosts, mounts,
snapshots, replication, backups and any legal hold. **If you aren't sure, stop.** Make sure
its hosts can't write to it.

## 3. Create the Pairs and Start the Copy

1. Use Dell's steps, **one at a time**. Check every pair before each step. Don't skip
   prompts or use force.
2. If Dell's plan uses adaptive copy for the first copy, **R2 isn't fully protected yet**.
   Switch to synchronous mode using Dell's steps.
3. Watch both arrays, the links and the apps. If anything unexpected happens, **stop and
   contact Dell Support**. Don't reverse the copy.

## 4. Check It Before You Rely on It

1. Check that **every pair** is in synchronous mode and `Synchronized`, on both arrays.
2. Check consistency protection for **every device the app uses**.
3. Check the app's speed at its **busiest times**, and that alerts reach the right people.
4. Use a supported test that **won't change production** to check the whole app. Don't use a
   real failover as a test.

---

## See also

- [Srdf S — Procedures](../operations/procedures/)
- [Srdf S — Common Issues](../troubleshooting/common-issues/)
- [Srdf S — How It Works](../architecture/how-it-works/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
