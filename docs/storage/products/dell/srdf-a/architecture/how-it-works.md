---
tags:
  - architecture
  - dell
description: "How SRDF/A copies data, and why its status alone doesn't show which copy is right."
---
# SRDF/A — How It Works

<div class="kb-summary">
How SRDF/A copies data, and why its status alone doesn't show which copy is right.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Host writes to R1" {shape: rectangle}
s2: "R1 collects writes in a cycle" {shape: rectangle}
s3: "The cycle waits to be sent" {shape: rectangle}
s4: "SRDF/A sends it to R2" {shape: rectangle}
s5: "R2 commits the cycle" {shape: rectangle}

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

## How SRDF/A Copies Data

SRDF/A is **asynchronous**, so R2 is normally behind R1.

1. SRDF/A collects new writes on R1 during a **capture cycle**.
2. After the minimum cycle time, it adds the cycle to a queue to send.
3. It sends the cycle to R2, then commits it there.

R1 can have **two or more cycles**, so one cycle time **doesn't tell you how much data you
could lose**. Check how much hasn't reached R2 and when it was last up to date.

## Consistency

With consistency protection **on**, if data can't be copied from R1 to R2, **every device
in the group** becomes not ready on the links. With it **off**, only the devices with the
problem stop, and **the rest carry on**. An app's data on R2 could then come from different
points in time. Check that **every device the app uses** is protected together.

Some consistency groups also depend on the SRDF daemon, **`storrdfd`**. Dell says:

- It's **off by default**, and must be turned on. The group must be created for SRDF
  consistency and **enabled** too.
- Each host that runs it must also run the base daemon, **`storapid`**.
- It runs on **each host where SRDF consistency is required**.
- Without Group Naming Services (GNS), you have to recreate an updated group on **each of
  those hosts**.

If a host is missed, it could have an **old list of devices**, so compare the group on every
host.

**Don't restart these daemons just to clear an error.** First, find out which groups and
hosts rely on them. Contact Dell Support if you aren't sure.

For SRDF/A groups that use **Multi-Session Consistency (MSC)**, `storrdfd` also switches
cycles and manages when data is committed to R2. **Check that it's working as planned.**

!!! danger "`Consistent` doesn't mean both sides are up to date"
    It can miss changes that **R1 still needs from R2**. Check invalid tracks on **both
    sides**, and check the data with the app owners. Follow the
    [health checks](../operations/health-checks.md).

## Cache and Delta Set Extension

SRDF/A holds cycle data in **cache**. **Delta Set Extension (DSE)** can move some of it to
pool storage. DSE helps with short problems, but **doesn't fix a link that's always too
slow**. Don't follow old SRDF/A journal advice. Dell's guide doesn't mention an SRDF/A
journal.

## Resync

While a resync is running, **R2 might not be consistent**. Dell recommends protecting a
consistent copy of R2 first. If R1 fails during the resync, that copy may be your **only
good one**. Follow the [SRDF safety steps](../operations/procedures.md#before-any-srdf-change).

---

## See also

- [Srdf A — Design Standards](../design-standards/)
- [Srdf A — Integrations](../integrations/)
- [Srdf A — Deploy](../../deploy/)
