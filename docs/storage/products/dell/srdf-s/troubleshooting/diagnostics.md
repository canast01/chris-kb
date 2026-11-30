---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to collect SRDF/S evidence from both sites without changing replication."
---
# SRDF/S — Diagnostics

<div class="kb-summary">
How to collect SRDF/S evidence from both sites without changing replication.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Contact Dell if apps are affected" {shape: rectangle}
s2: "Record failures and automatic actions" {shape: rectangle}
s3: "Collect read-only results from both sites" {shape: rectangle}
s4: "Check hosts, delays and links" {shape: rectangle}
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

!!! danger "Don't change replication or repair a link to collect evidence"
    If an app is down or data may be wrong, contact Dell Support now. **Don't wait to finish
    these steps.**

## 1. Record What Happened

- The affected apps, array IDs, groups, pairs, hosts and links
- The exact errors, times and time zone
- Recent changes, and **every manual or automatic SRDF action**
- **When each link failed and returned**

## 2. Check Both Arrays

1. Use the read-only [query](../operations/health-checks.md#query-an-srdfs-group), and save
   the **full results**, including errors.
2. Compare every pair with the approved list. Record its role, mode, state, links and
   invalid tracks.
3. Record consistency protection, and the **domino, autolink recovery, link limbo and skew**
   settings. Use read-only steps from Dell's guide.
4. If you can't check one side, record it as **unknown**.

## 3. Check Hosts, Delays and Links

Compare the app's write delays with **both arrays and every path** over the same period. Match
each disk's WWN. A `ping` might take a different path, so **it can't prove that SRDF is
healthy**. Don't write to a disk to test it.

## 4. Protect the Evidence

Ask Dell which logs they need, and collect them with the guides for your versions. Logs can
include private details, so only upload them to the right case. If it might be an attack,
**involve security before you change or collect anything else**.

Then follow the [escalation steps](escalation.md).

---

## See also

- [SRDF/S — Common Issues](../common-issues/)
- [SRDF/S — Escalation](../escalation/)
- [SRDF/S — Health Checks](../../operations/health-checks/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
