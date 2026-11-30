---
tags:
  - troubleshooting
  - srdf
  - dell
  - known-issues
description: "SRDF/A behavior that can mislead people, and where to check bugs for your exact version."
---
# Dell SRDF/A — Known Issues and Error Codes

<div class="kb-summary">
SRDF/A behavior that can mislead people, and where to check bugs for your exact version.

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

This isn't a bug list. The table covers **how SRDF/A works** in Dell's 10.4 guide, and what
to do safely. For bugs and fixes, check the release notes for your **exact array,
PowerMaxOS and Solutions Enabler versions**, or ask Dell Support. Don't use the old error
list or its fixes.

## SRDF/A Behavior

| Issue | Affected Versions | What it can mean | What to do | Fixed In |
|---|---|---|---|---|
| A pair is `Consistent`, but R1 still needs changes | See the 10.4 guide | A normal check can miss changes that R2 has and R1 doesn't | Check invalid tracks on **both sides**. Don't run a resync to see if it helps | Not a bug |
| Failover, split or suspend takes a long time | See the 10.4 guide | By default, it waits for the current cycle | Check both arrays and contact Dell Support. **Don't use `-immediate` just to save time** | Not a bug |
| There are invalid tracks after `-immediate` | See the 10.4 guide | They can be on **both sides** | Protect every copy, and get help choosing the right action | Not a bug |
| Only some devices stop copying | See the 10.4 guide | This can happen when consistency is **off**. R2 could have data from different times | Don't use R2 until **everything the app uses** has been checked | Not a bug |
| A suspend fails | See the 10.4 guide | Suspend doesn't work in domino mode, but there could be another cause | Read the exact error and contact Dell Support. **Don't force it** | Not a bug |

For any problem, use the [SRDF safety steps](../operations/procedures.md#before-any-srdf-change).

---

## See also

- [Dell SRDF-A — Common Issues](../common-issues/)
- [Dell PowerMax — Known Issues](../../powermax/troubleshooting/known-issues.md)
- [Dell SRDF-S — Known Issues](../../srdf-s/troubleshooting/known-issues.md)
