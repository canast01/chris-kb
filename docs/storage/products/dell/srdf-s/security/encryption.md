---
tags:
  - dell
  - security
description: "How to check SRDF/S encryption and test its effect on each write."
---
# SRDF/S — Encryption

<div class="kb-summary">
How to check SRDF/S encryption and test its effect on each write.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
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
    Check **the whole path**. Encrypting stored data doesn't encrypt the link.

1. Find out what your security rules need, and what your **exact hardware and version**
   support. Don't use encryption steps from old pages.
2. Host writes wait for R2, so test how encryption affects **the app at its busiest times**,
   including with a failed path.
3. Plan for key recovery and expiry at both sites.
4. A change could interrupt a link. Check **autolink recovery, domino mode and link limbo**,
   and protect R2 first. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

Use the [full encryption checks](../../srdf-a/security/encryption.md) too.

---

## See also

- [Srdf S — Hardening](../hardening/)
- [Srdf S — Authentication](../authentication/)
- [Srdf S — Access Control](../access-control/)

## Verify

- Each part of the path meets your security rules
- Keys can be recovered, and expiry alerts work
- **Every pair**, path and app was checked after the change
