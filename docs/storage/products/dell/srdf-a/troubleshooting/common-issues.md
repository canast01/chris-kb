---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "What to check first when SRDF/A is slow, suspended or inconsistent."
---
# SRDF/A — Common Issues

<div class="kb-summary">
What to check first when SRDF/A is slow, suspended or inconsistent.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
q: "What do you see?" {shape: diamond}
b: "R2 falls further behind"
s: "Group is suspended"
x: "Split, partitioned or invalid"
f: "R2 is short of space"
b1: "Compare writes, links, cache and DSE"
s1: "Find who or what stopped it"
x1: "Both sides may have changed"
f1: "Find the pool. Plan space with Dell"
z: "Protect every copy before you act" {shape: hexagon}
q -> b -> b1 -> z
q -> s -> s1 -> z
q -> x -> x1 -> z
q -> f -> f1 -> z
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "Don't resync or restore until you know which copy is right"
    The wrong direction can overwrite good data. **Protect every copy first.**

1. Check which apps are affected. Save the exact error and time, and any recent changes.
2. Run the [health checks](../operations/health-checks.md) at both sites. **A failed, empty
   or partial check means unknown.**
3. If apps are down or data may be wrong, tell the incident lead and contact Dell Support
   now.

## SRDF/A Is Falling Behind

1. Check how old R2's data is and how much hasn't reached it. Is it getting worse?
2. Compare host writes, **every link**, cache, DSE and its pool, and both arrays over the
   same period.
3. Check for unusual jobs, failed paths and other systems that share the link.
4. With the app owners, reduce new writes safely if you need to. **Don't stop a backup or
   other group without checking the risk.**
5. Don't change cycle, pacing, priority or DSE settings without Dell's guide and an approved
   plan. They can affect other groups or host performance.

## A Group Is Suspended

1. Find out **who or what suspended it, and why**. Check both arrays and host writes.
2. Check R2's age, every pair, consistency, and invalid tracks on **both sides**.
3. If a link is down, check **automatic recovery** and protect every copy **before the
   repair**. **Don't resume replication just because the link works again.** Protect a consistent R2 copy, and
   check the copy direction first.
4. Get approval for one action, using the [SRDF safety
   steps](../operations/procedures.md#before-any-srdf-change).

## Pairs Are Split, Partitioned or Invalid

**Both sides may have changed, or you may not be able to check one side.** Block host writes
safely, protect every copy, and compare the data with the app owners. Contact Dell Support.
Don't choose a side by its R1 or R2 name.

## R2 Is Short of Space

1. Contact Dell Support early. Check **which pool and devices are affected**, and whether R2
   still has usable data.
2. Protect a usable recovery copy **if there's a safe place with enough space**. A new copy
   could also use up space in the full pool.
3. Plan more space with Dell. Check what else uses the pool, and don't delete anything
   without its owner's approval.
4. Before you restart replication, check every pair and the copy direction. **More space
   doesn't repair the data.**

---

## See also

- [Srdf A — Diagnostics](diagnostics.md)
- [Srdf A — Escalation](escalation.md)
- [Srdf A — Health Checks](../operations/health-checks.md)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
