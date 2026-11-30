---
tags:
  - architecture
  - dell
description: "How to use recovery, snapshot and monitoring tools with SRDF/A without losing control of the copies."
---
# SRDF/A — Integrations

<div class="kb-summary">
How to use recovery, snapshot and monitoring tools with SRDF/A without losing control of the copies.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Check which hosts can write" {shape: rectangle}
s4: "Get approval before a change" {shape: rectangle}
s5: "Check every pair and the app" {shape: rectangle}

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

## Check Every Tool

1. Check that the **exact versions** of the tool, adapter, Solutions Enabler and arrays work
   together.
2. Find out every SRDF action it can run, **including during a test, cleanup or failure**.
3. Give it its own account with the least access. Keep certificate and SSH host key checks
   on.
4. Test what happens if the connection drops, data is missing, or only some actions work.
   **It must never report those as healthy.**
5. Record who can stop it, and how to do that **without changing replication**.

## Site Recovery Manager

Use a storage adapter (SRA) that supports your exact setup. **Custom steps can change
production during an SRM test.** Follow the [safe test
steps](../../../../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test)
and the SRDF safety steps.

## Snapshots and Copies

Dell recommends protecting a **consistent copy of R2 before a resync**. Choose a method that
works with your SRDF setup, and follow Dell's TimeFinder guide for your version.

!!! danger "A copy action can overwrite or remove data"
    Check the source, target, copy direction, hosts and expiry. **Don't link, restore or
    terminate a copy just to clear an error.** The SRDF guide says that existing copy
    sessions can also stop some SRDF actions.

## Monitoring

Alert on failed queries, **missing pairs**, old data and changes of state. A tool that gets
no data must report **unknown**, never healthy.

---

## See also

- [Srdf A — How It Works](../how-it-works/)
- [Srdf A — Design Standards](../design-standards/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
