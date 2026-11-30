---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to get help with SRDF/A, what to send, and what not to change first."
---
# SRDF/A — Escalation

<div class="kb-summary">
How to get help with SRDF/A, what to send, and what not to change first.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Tell the incident lead" {shape: rectangle}
s2: "Contact Dell Support" {shape: rectangle}
s3: "Protect every copy" {shape: rectangle}
s4: "Send the results from both sites" {shape: rectangle}
s5: "Get approval before a change" {shape: rectangle}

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

!!! danger "If apps are down or data may be wrong, get help now"
    Tell the incident lead and contact Dell Support. **Don't wait to collect logs.** If lives
    or safety are at risk, follow your emergency plan first.

## Contact Dell Support

1. Use [Dell Support](https://www.dell.com/support) or the details in **your contract**.
   Don't use phone numbers, severity levels or response times from old pages.
2. Say it involves **SRDF/A and possible data loss**. Give both array IDs, and the versions
   and SRDF setup.
3. If hosts, networks or recovery tools are involved, contact those teams too. Share the
   case numbers.
4. Ask who owns the case and when you'll hear back.

## What to Send

| Information | Details |
|---|---|
| **What's affected** | Apps, sites, groups and pairs |
| **Copies** | Which hosts can write to each one, how old its data is, and which one the owner trusts |
| **Status** | Results from **both arrays**, including errors. If you can't check a side, say it's **unknown** |
| **Actions** | Every command, automatic action and recent change, with times |
| **Protection** | Snapshots, copies and separate backups, including when they expire |
| **Evidence** | The logs Dell asks for. Use the [diagnostic steps](diagnostics.md) |

Don't put passwords or keys in the case. Have an approved administrator run any remote
session, and watch every step.

## What Not to Do

Get approval from the incident lead and advice from Dell before you:

- Fail over, fail back, establish, restore, update, split or swap
- Suspend, resume or resync replication, or turn consistency on or off
- Use an option that skips prompts, forces an action or drops the session immediately
- Change devices, masking or host access
- Link, restore, delete or terminate a snapshot or copy
- Write to, format or repair a disk

**The incident lead may need to act quickly to prevent harm.** If they do, record who
approved it, when, and what was known about **both copies**.

## If You Need More Help

Update the case with what's affected now and the decision you need. Ask to escalate it using
the options in your contract, and contact your Dell account team if you have one.

---

## See also

- [SRDF/A — Diagnostics](../diagnostics/)
- [SRDF/A — Common Issues](../common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
