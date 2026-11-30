---
tags:
  - dell-srdf-a
  - faq
  - operations
description: "Answers to common SRDF/A questions about status, failover, resync and data loss."
---
# Dell SRDF/A (Asynchronous Replication) — Frequently Asked Questions

<div class="kb-summary">
Answers to common SRDF/A questions about status, failover, resync and data loss.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Find your question" {shape: rectangle}
s2: "Check your exact version and setup" {shape: rectangle}
s3: "Follow the safety steps" {shape: rectangle}
s4: "Get help before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

## General

**Q: Does `Consistent` mean that both sides match?**

A: **No.** R2 is normally behind R1. It can also miss changes that R1 still needs from R2.
Check invalid tracks on **both sides**.

**Q: Does the cycle time tell me how much data I could lose?**

A: **No.** Several cycles can be waiting. Check how much hasn't reached R2, when it was last
up to date, and what the app needs.

## Configuration

**Q: What does DSE mean?**

A: **Delta Set Extension.** It moves some SRDF/A cycle data from cache to pool storage. It
doesn't fix a link that's always too slow.

**Q: Does SRDF/A use a journal?**

A: Dell's 10.4 guide doesn't mention one. Check **cache, DSE and its pool**, using the guide
for your version.

## Operations

**Q: Can I fail over just some of an app's devices?**

A: **Don't.** Its data could come from different points in time. Use a plan that protects
**everything the app needs** together, and get help from Dell Support.

**Q: Can I use `-immediate` if an action seems stuck?**

A: **Don't use it just to save time.** It drops the SRDF/A session without waiting for the
current cycle, and can leave invalid tracks on **both sides**. Contact Dell Support first.

**Q: Does a split permanently break replication?**

A: Not by itself. It suspends the links and lets hosts write to R2. **Both sides can then
change**, so choosing the wrong resync direction can destroy data.

## Troubleshooting

**Q: The link is working again. Should I resume replication?**

A: **Not yet.** Find out why it stopped. Check both arrays, which copy is right, invalid
tracks and the copy direction. **Protect R2 first.**

**Q: A check returned nothing. Is everything OK?**

A: **No.** It may have failed. **That side's state is unknown.**

## Backup and Recovery

**Q: Does SRDF/A replace a backup?**

A: **No.** It can copy deleted or damaged data. Keep a separate, protected backup and test
restoring the whole app.

**Q: Why protect R2 before a resync?**

A: R2 might not be consistent until the resync finishes. If R1 fails before then, the
**protected copy may be your only good one**.

---

## See Also

- [Dell SRDF/A (Asynchronous Replication) Operations](index.md)
- [Dell SRDF/A (Asynchronous Replication) Troubleshooting](../../../../troubleshooting/index.md)
