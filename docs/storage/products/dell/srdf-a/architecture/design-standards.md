---
tags:
  - architecture
  - dell
description: "How to plan SRDF/A for busy times, outages, consistency and safe recovery."
---
# SRDF/A — Design Standards

<div class="kb-summary">
How to plan SRDF/A for busy times, outages, consistency and safe recovery.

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

## Agree the Targets

1. Ask each app owner how much data they can afford to lose, and how long the app can be
   down. **Don't promise that the cycle time is the most you could lose.**
2. List **every device** each app uses, including logs and other systems it needs. Protect
   them together.
3. Agree who decides which copy is right, and who can approve a failover.

## Plan the Link and Cache

- Measure writes over time, **including the busiest periods**. Don't use fixed bandwidth
  formulas or lag limits from old pages.
- Plan for a slow or failed link, catching up, a resync, and growth. Test it with Dell's
  sizing tools.
- Choose cycle, priority, pacing, cache, DSE and pool settings with Dell's guide. **Changing
  one can affect other groups or host performance.**
- Watch R1, R2, the links, cache, and DSE pools. Set alerts that leave time to act.

## Plan Recovery

1. Keep a separate, protected backup. **Replication can copy deleted or damaged data.**
2. Plan how you'll protect a **consistent R2 copy before a resync**. Make sure there's space,
   and that people know what it's for.
3. Plan how to **block one site** when you can't reach it.
4. Write down every pair, role, host and copy direction. Roles can change after a swap.
5. Practice away from production, then use an approved test plan. **Don't use a real
   failover as a test.**

## Use Clear Names

Include the site, app and group in names. **A name doesn't prove which copy is right**, so
always check the array IDs, devices, roles and hosts.

---

## See also

- [Srdf A — How It Works](../how-it-works/)
- [Srdf A — Integrations](../integrations/)
- [Srdf A — Deploy](../../deploy/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
