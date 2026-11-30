---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to collect SRDF/A evidence from both sites without changing replication."
---
# SRDF/A — Diagnostics

<div class="kb-summary">
How to collect SRDF/A evidence from both sites without changing replication.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Contact Dell if apps are affected" {shape: rectangle}
s2: "Record what happened" {shape: rectangle}
s3: "Collect read-only results from both sites" {shape: rectangle}
s4: "Check hosts and links" {shape: rectangle}
s5: "Protect and share the evidence" {shape: rectangle}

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

!!! danger "Don't change replication to collect evidence"
    If apps are down or data may be wrong, contact Dell Support now. **Don't wait to finish
    these steps.** Don't write to a disk to test it.

## 1. Record What Happened

- The affected apps, array IDs, groups, pairs and hosts
- The exact errors, times and time zone
- Recent changes, and **every SRDF command or automatic action**
- Which hosts can write to each copy, and how you know

## 2. Check Both Arrays

1. Use the read-only [health check](../operations/health-checks.md#query-an-srdfa-group) and
   Dell's guide. Save the **full results**, including errors.
2. Compare every pair with the approved list. Record its role, mode, state, links and
   invalid tracks.
3. Check the cycles, links, cache, DSE and its pool. Don't use `showperf`, `perf summary` or
   `queryall` from old pages. **They aren't in Dell's 10.4 SRDF guide.**
4. If you can't check one side, record its state as **unknown**.

## 3. Check Hosts and Links

Check every host's storage paths and errors. Match disks by WWN. Check **every SRDF path**,
including any network equipment between the sites. One working path doesn't prove that they
all work.

## 4. Protect the Evidence

Find out which array, Solutions Enabler and network logs Dell needs. Collect them using the
guides for your versions. They can include private details, so limit who can open them, and
only upload them to the correct support case. If it might be an attack, **involve security
before you change or collect anything else**.

Then follow the [escalation steps](escalation.md).

---

## See also

- [SRDF/A — Common Issues](../common-issues/)
- [SRDF/A — Escalation](../escalation/)
- [SRDF/A — Health Checks](../../operations/health-checks/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
