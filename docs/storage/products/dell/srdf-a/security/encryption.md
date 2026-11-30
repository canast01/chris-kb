---
tags:
  - dell
  - security
description: "How to check SRDF/A encryption and plan key or link changes safely."
---
# SRDF/A — Encryption

<div class="kb-summary">
How to check SRDF/A encryption and plan key or link changes safely.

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

!!! warning "A private link isn't always encrypted"
    Dark fibre, Fibre Channel, a VLAN or a private network **doesn't prove that data is
    encrypted**. Ask your security team what you need.

1. Check which parts of the path are encrypted: the arrays, SRDF link, network equipment and
   stored data. **One doesn't cover the others.**
2. Check the support, setup and status for your **exact hardware and version** in Dell's
   guides. Don't use encryption names or commands from old pages.
3. Find out who manages the keys and certificates, when they expire, and how to recover them
   if a site is down.
4. Ask Dell how a change could affect links, performance and replication. **Don't assume
   there won't be downtime.**
5. Before a change, check both arrays and **protect recovery copies**. Follow the [SRDF
   safety steps](../operations/procedures.md#before-any-srdf-change).
6. Afterwards, check encryption on the **whole path**, every pair, alerts and recovery.

---

## See also

- [Srdf A — Hardening](../hardening/)
- [Srdf A — Authentication](../authentication/)
- [Srdf A — Access Control](../access-control/)

## Verify

- Each part of the path meets your security rules
- Keys and certificates can be recovered, and expiry alerts have an owner
- **Every pair** and path was checked after the change
