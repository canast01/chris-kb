---
tags:
  - architecture
  - dell
description: "How to plan SRDF/S for speed, link failures, consistency and safe recovery."
---
# SRDF/S — Design Standards

<div class="kb-summary">
How to plan SRDF/S for speed, link failures, consistency and safe recovery.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
f: "All links fail"
q: "What did you decide?" {shape: diamond}
k: "App keeps running. R2 falls behind"
s: "Domino mode: the app can stop"
b: "Link comes back"
a: "Autolink on: can copy by itself"
m: "Autolink off: people check first"
f -> q
q -> k: "app first"
q -> s: "data first"
k -> b
s -> b
b -> a
b -> m
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

## Test the Delay

Each write waits for the array with R2. **Don't use distance, delay or formula limits from
old pages.** They weren't checked.

1. Get the supported limits for your **exact arrays and links** from Dell.
2. Agree the most delay each app can handle. Test its **real writes at the busiest times**,
   including when a path fails.
3. Use Dell's sizing tools to plan for growth, lost paths and a resync. A `ping` result
   **doesn't prove that the storage will be fast enough**.

## Decide What Happens When a Link Fails

Agree these with the app owners and Dell:

- Which matters more: keeping the app running, or stopping writes to protect the data?
- Should **domino mode** be used? It can stop the app's writes.
- Should **autolink recovery** be on? It can act before anyone has checked the copies.
- Is **link limbo** safe for your apps? Dell warns against **more than 10 seconds** when SRDF
  restarts in synchronous mode.
- How will you **block one site** when you can't reach it?

Don't change these settings on a live system to test them.

## Plan Consistency and Recovery

1. Put **every device the app uses** in the right consistency group, including its logs. Check
   the whole group's protection.
2. Plan how to protect a consistent R2 copy **before any resync**. This is also needed
   **before a link repair**, because copying might start automatically.
3. Keep a separate, tested backup. **SRDF/S can copy deleted or damaged data.**
4. Write down every pair, host, role and copy direction. Roles can change.
5. Agree recovery times from **your own tests**. Never use a real failover as a test.

---

## See also

- [Srdf S — How It Works](how-it-works.md)
- [Srdf S — Integrations](integrations.md)
- [Srdf S — Deploy](../deploy/index.md)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
