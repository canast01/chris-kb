---
tags:
  - dell
  - security
description: "How to limit who can change SRDF/A, and keep emergency access working."
---
# SRDF/A — Access Control

<div class="kb-summary">
How to limit who can change SRDF/A, and keep emergency access working.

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

## Separate Reading from Changing

1. List who needs to **view** SRDF and who needs to **change** it. Give each person their
   own account with the least access.
2. Don't give people access to all of `symrdf` and call it read-only. **It can both read and
   change data.** Don't rely on blocking a few actions.
3. Use the array and Solutions Enabler controls in Dell's security guide. On a separate test
   system, prove that a read-only user **can't make any changes**.
4. Limit high-risk access to approved people, and record every use. Review access regularly.
5. Keep emergency access that works if a site, network or directory is down. Agree who can
   approve it.

## Prevent the Wrong Copy Direction

Prompts help, but **don't rely on one setting or variable**. A script can skip them. Before
each action, have a second person check the source, target, direction and **every pair**. Use
the [SRDF safety steps](../operations/procedures.md#before-any-srdf-change).

If someone may have misused an account, **contact your security team straight away**. Save
the logs. Before anyone removes its access, check what uses it and that emergency access
still works.

---

## See also

- [Srdf A — Authentication](../authentication/)
- [Srdf A — Hardening](../hardening/)
- [Srdf A — Encryption](../encryption/)

## Verify

- Read-only users **can't make any changes**, and this was tested away from production
- Each high-risk action needs approval and is logged
- Emergency access works, and unused access has been removed safely
