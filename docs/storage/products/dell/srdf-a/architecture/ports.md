---
tags:
  - srdf
  - srdf-a
  - dell
  - powermax
  - networking
  - firewall
  - ports
  - replication
description: "How to plan and check SRDF/A networks without relying on unchecked port lists."
---
# Dell SRDF/A — Ports and Network Requirements

<div class="kb-summary">
How to plan and check SRDF/A networks without relying on unchecked port lists.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Find your exact hardware and version" {shape: rectangle}
s2: "Get the official port list" {shape: rectangle}
s3: "Check every source and target" {shape: rectangle}
s4: "Check both arrays before a change" {shape: rectangle}
s5: "Check every path and pair" {shape: rectangle}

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

!!! warning "Don't use port numbers from old pages"
    They weren't checked for your setup, and the old test turned off certificate checks.
    Find out what uses a rule **before you remove it**.

## Plan Each Connection

| Connection | What to check |
|---|---|
| **SRDF over Fibre Channel** | Director ports, zoning and **every path**. Any link that uses IP between the sites also needs network checks |
| **SRDF over IP** | Source, target, direction, packet size, loss, bandwidth and firewall rules, using the guide for your hardware |
| **Management** | Each approved Solutions Enabler or Unisphere system, and the array it connects to |
| **Other systems** | DNS, time, logs, alerts and sign-in, if you use them |

Get the official ports from the guides for your **exact hardware and version**. If one isn't
clear, ask Dell Support. Don't assume that a link is encrypted just because it's private.

## Change a Network Safely

1. Check both arrays, **every pair**, and the copy with the right data. Follow the [SRDF
   safety steps](../operations/procedures.md#before-any-srdf-change).
2. Find out what else uses the same links. Plan for lost paths, and for what happens when
   they come back.
3. Save the current settings. Get approval at both sites, and agree when you'll stop.
4. Change one thing at a time. If anything unexpected happens, **stop**. Don't resume or
   resync replication to see if it helps.

---

## See also

- [Dell SRDF/A — Architecture](../how-it-works/)
- [Dell SRDF/S — Ports](../../srdf-s/architecture/ports.md)
- [Dell PowerMax — Ports](../../powermax/architecture/ports.md)

## Verify

- Every planned path works **in the right direction**, and other systems can't connect
- **Every pair** was checked on both arrays. An open port doesn't prove replication works
- Alerts are sent for failed paths and missing data
