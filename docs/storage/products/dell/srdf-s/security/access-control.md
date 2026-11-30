---
tags:
  - dell
  - security
description: "How to limit who can change SRDF/S, and keep emergency access working."
---
# SRDF/S — Access Control

<div class="kb-summary">
How to limit who can change SRDF/S, and keep emergency access working.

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

1. Keep viewing separate from making changes. **Don't call access to all of `symrdf`
   read-only.**
2. Limit and log changes to replication, modes, consistency, device states, and the domino,
   autolink and link limbo settings. **Any of these could affect data or stop an app.**
3. Before a risky action, have a second person check the source, target, direction and every
   pair. **Don't rely on a prompt or one setting.**
4. Keep tested emergency access for when a site, network or directory is down. Agree who can
   approve it.

Follow the [full access steps](../../srdf-a/security/access-control.md), and the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) for changes.

---

## See also

- [Srdf S — Authentication](../authentication/)
- [Srdf S — Hardening](../hardening/)
- [Srdf S — Encryption](../encryption/)

## Verify

- Tests away from production prove that read-only users **can't make changes**
- Emergency access works, and every use is logged
