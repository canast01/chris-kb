---
tags:
  - srdf
  - srdf-s
  - dell
  - powermax
  - networking
  - firewall
  - ports
  - replication
description: "How to plan and check SRDF/S links without relying on unchecked port or delay limits."
---
# Dell SRDF/S — Ports and Network Requirements

<div class="kb-summary">
How to plan and check SRDF/S links without relying on unchecked port or delay limits.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Find your exact hardware and version" {shape: rectangle}
s2: "Get the official ports and limits" {shape: rectangle}
s3: "Check the automatic link settings" {shape: rectangle}
s4: "Protect R2 before a repair" {shape: rectangle}
s5: "Check every path, pair and app" {shape: rectangle}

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

!!! warning "Don't use port or delay limits from old pages"
    They weren't checked for your setup. Find out what uses a firewall rule **before you
    remove it**.

## Plan Each Connection

| Connection | What to check |
|---|---|
| **SRDF over Fibre Channel** | Every director port, zone and path, and any IP links between the sites |
| **SRDF over IP** | Every source, target and direction, packet size, loss, delay, bandwidth and firewall rule |
| **Management** | Each approved Solutions Enabler or Unisphere system, and the array it manages |

Get the official ports and limits for your **exact hardware and version** from Dell. Don't
assume that a private link is encrypted. A `ping` might take a different path, so **don't use
it to approve SRDF/S**.

## Before You Repair or Change a Link

1. Check **autolink recovery, domino mode and link limbo**. The array might act by itself
   when the link returns.
2. Check both arrays, every pair, and which copy has the right data. Protect R2. Follow the
   [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).
3. Find out what else uses the link. Get approval at both sites, and agree when you'll stop.
4. Change one thing at a time. Watch **both arrays and the apps**. If anything unexpected
   happens, stop and contact Dell Support.

---

## See also

- [Dell SRDF/S — Architecture](../how-it-works/)
- [Dell SRDF/A — Ports](../../srdf-a/architecture/ports.md)
- [Dell PowerMax — Ports](../../powermax/architecture/ports.md)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
