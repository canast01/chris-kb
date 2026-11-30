---
tags:
  - dell-srdf-s
  - faq
  - operations
description: "Answers to common SRDF/S questions about data loss, modes, links and failover."
---
# Dell SRDF/S (Synchronous Replication) — Frequently Asked Questions

<div class="kb-summary">
Answers to common SRDF/S questions about data loss, modes, links and failover.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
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

**Q: Does SRDF/S guarantee that I'll never lose data?**

A: **No.** A host's write is confirmed after the array with R2 has received and checked it.
But R2 can fall behind if replication is suspended or the mode changes. SRDF/S also copies
deleted or damaged data.

**Q: Is `Consistent` a healthy state for SRDF/S?**

A: It's the normal state for **asynchronous** pairs. For SRDF/S, check that every pair is in
**synchronous mode and `Synchronized`**.

## Configuration

**Q: How far apart can the sites be?**

A: Get the supported limits for your exact setup from Dell, then test **your app's writes at
busy times**. Don't use one distance or `ping` limit for every setup.

**Q: Does SRDF/S use bias?**

A: Bias is part of **SRDF/Metro**. Don't use Metro steps on a normal SRDF/S pair.

**Q: Should I use adaptive copy to speed up maintenance?**

A: **Not just for speed.** Dell says adaptive copy disk mode can't fully protect against data
loss. R2 might not have a dependent-write consistent copy. Follow Dell's steps for your exact
change.

## Operations

**Q: Will switching to async prevent data loss during maintenance?**

A: **No.** R2 is then normally behind R1. Agree the risk with the app owners, and follow
Dell's steps for your exact maintenance.

**Q: Can I check one state for a whole group?**

A: Yes, but **read the whole message**. Only `All devices` covers every device **in that
group**. If you check several states, each device can be in any of them.

## Troubleshooting

**Q: R2 says `Not Ready`. Should I fail over?**

A: **Not because of that alone.** Check both arrays, the full pair state, host access and
which copy is right. Then use the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

**Q: The link has been repaired. Should I resume?**

A: **Not yet.** If autolink recovery is on, the array **might already be acting by itself**.
Check both arrays and tell Dell Support. Next time, check this setting and protect R2
**before the repair**.

**Q: Why did the app stop when the links failed?**

A: There could be several causes. One is **domino mode**, which can stop host writes to
protect data. Contact Dell Support, and **don't make R1 ready just to restart the app**.

## Backup and Recovery

**Q: Is R2 a backup?**

A: **No.** Keep a separate, protected backup, and test restoring the whole app.

---

## See Also

- [Dell SRDF/S (Synchronous Replication) Operations](index.md)
- [Dell SRDF/S (Synchronous Replication) Troubleshooting](../../../../troubleshooting/index.md)
