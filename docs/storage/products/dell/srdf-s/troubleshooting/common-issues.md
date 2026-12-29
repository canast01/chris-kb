---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "What to check first when SRDF/S is slow, suspended, split or unreachable."
---
# SRDF/S — Common Issues

<div class="kb-summary">
What to check first when SRDF/S is slow, suspended, split or unreachable.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
q: "What do you see?" {shape: diamond}
w: "Writes are slow"
l: "A link is down"
s: "Suspended"
x: "Split, partitioned or invalid"
w1: "Compare host, arrays and links"
l1: "Check autolink BEFORE the repair"
s1: "R2 may be behind. Find the cause"
x1: "Block writes. Compare the data"
p: "Protect R2 before any copying" {shape: hexagon}
q -> w -> w1
q -> l -> l1 -> p
q -> s -> s1 -> p
q -> x -> x1 -> p
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "Protect the copies before you repair a link or resync"
    A repaired link might start copying **automatically**. A resync in the wrong direction
    can **overwrite good data**.

1. Check which apps are affected. Save the exact errors and times, and any recent changes.
2. Run the [health checks](../operations/health-checks.md) at both sites. **Missing results
   mean unknown.**
3. If an app is down or data may be wrong, tell the incident lead and contact Dell Support
   now.

## Writes Are Slow

1. Compare the app, hosts, **both arrays** and every link over the same period. Use your own
   tested limits. `ping` alone **doesn't show the cause**.
2. Check for lost paths, errors, unusual jobs and other systems using the link.
3. Reduce work safely with the app owners, if you need to. **Don't change the mode or suspend
   replication just to speed it up.** R2 could fall behind.

## A Link Is Down

1. **Before anyone repairs it**, check **autolink recovery, domino mode and link limbo**. If
   you can't, ask Dell how to repair it safely.
2. Check both arrays, if you can. Find out which copy is right, and whether both have
   changed.
3. Protect a consistent R2 copy and the other copies you need. Then follow the [link repair
   steps](../operations/procedures.md#repair-a-link).

If the link has **already returned**, check for any automatic copying, and tell Dell Support
straight away. **Don't reverse or stop it by guesswork.**

## A Group Is Suspended

Find out **who or what suspended it, and why**. It could be consistency protection, a planned
change or a fault. If R1 kept changing, **R2 is behind**. Protect R2 and check the copy
direction before you resume. Don't turn off consistency protection to clear the problem.

## Pairs Are Split, Partitioned or Invalid

- **`Split`:** both sides are ready to their hosts, so **both may have changed**.
- **`Partitioned`:** the remote array can't be reached on that path, or there's a half or
  duplicate pair. **You may not know what the other side is doing.**
- **`Invalid`:** no other state applies. There could be a problem at the disk director level.

Block writes safely, protect every copy, and compare the data with the app owners. Contact
Dell Support. **Don't choose a copy by its R1 or R2 name**, and follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

## The Mode Is Wrong

Find out who or what changed it. **Adaptive copy can switch modes by itself** because of its
skew limit. Check R2 and the mode's history before anyone changes it back.

---

## See also

- [Srdf S — Diagnostics](diagnostics.md)
- [Srdf S — Escalation](escalation.md)
- [Srdf S — Health Checks](../operations/health-checks.md)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
