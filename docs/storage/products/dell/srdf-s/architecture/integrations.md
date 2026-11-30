---
tags:
  - architecture
  - dell
description: "How to use recovery, cluster, snapshot and monitoring tools safely with SRDF/S."
---
# SRDF/S — Integrations

<div class="kb-summary">
How to use recovery, cluster, snapshot and monitoring tools safely with SRDF/S.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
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

## SRDF/S Isn't SRDF/Metro

In a normal SRDF/S pair, R1 can be written to and R2 is protected from host writes.
**SRDF/Metro is different.** It lets hosts use both sides, and uses a witness or bias.

Don't use Metro's bias steps, or a two-site cluster design, with a normal SRDF/S pair. Check
that the whole design is supported **before any host can use both sites**.

## Recovery Tools

Find out every SRDF action a tool can run, **including during tests and cleanup**. Check that
all the versions work together. For VMware, use the [safe test
steps](../../../../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test).
A tool must report failed or missing data as **unknown**. See the [general integration
checks](../../srdf-a/architecture/integrations.md).

## Copies and Backups

A pair that's `Synchronized` when you make a copy **doesn't prove that the app can use the
copy**. Plan one for **every device the app uses, at the same point in time**, and test
restoring it. Follow Dell's TimeFinder guide for your SRDF setup.

!!! danger "A copy action can overwrite data"
    Check the source, target, copy direction and hosts. **Never link or restore to a target
    that has data you need.** There are no copy commands to use here.

---

## See also

- [Srdf S — How It Works](../how-it-works/)
- [Srdf S — Design Standards](../design-standards/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
