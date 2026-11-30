---
tags:
  - troubleshooting
  - srdf
  - dell
  - known-issues
description: "SRDF/S behavior that can mislead people, and where to check for real bugs."
---
# Dell SRDF/S — Known Issues and Error Codes

<div class="kb-summary">
SRDF/S behavior that can mislead people, and where to check for real bugs.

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

This isn't a bug list. It covers **how SRDF/S works** in Dell's 10.4 guide, and what to do
safely. For bugs and fixes, check the release notes for your **exact versions**, or ask Dell
Support. Don't use the old error list.

## SRDF/S Behavior

| Issue | Affected Versions | What it can mean | What to do | Fixed In |
|---|---|---|---|---|
| An app stops when links fail | See the 10.4 guide | There are several possible causes. Domino mode can make SRDF devices **not ready to hosts** | Contact Dell Support. **Don't make R1 ready just to restart the app** | Not always a bug |
| Copying starts after a link repair | See the 10.4 guide | Autolink recovery may have **restored the saved states** | Tell Dell Support now. Check both arrays and protect every copy. **Don't reverse or stop it by guesswork** | Not always a bug |
| An app fails when SRDF restarts in synchronous mode | See the 10.4 guide | One possible cause is link limbo set to **more than 10 seconds** | Contact Dell Support and the app owner. Don't change the timer as a quick fix | Not always a bug |
| The mode keeps changing | See the 10.4 guide | An adaptive copy device may be going above and below its **skew limit** | Check its history and R2. Don't assume it's always been synchronous | Not always a bug |
| A whole group stops copying | See the 10.4 guide | Consistency protection stops the group if **any R1 device** can't send its data | Find the cause. Protect R2 **before the cause is fixed, if you can**. Don't turn protection off to restart it | Not always a bug |
| A pair is `Partitioned` | See the 10.4 guide | The remote array can't be reached on that path, or there's a half or duplicate pair | Contact Dell Support. **Don't run a resync** | Not always a bug |

For any problem, use the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

---

## See also

- [Dell SRDF-S — Common Issues](../common-issues/)
- [Dell PowerMax — Known Issues](../../powermax/troubleshooting/known-issues.md)
- [Dell SRDF-A — Known Issues](../../srdf-a/troubleshooting/known-issues.md)
