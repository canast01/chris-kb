---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to get help with SRDF/S, what to send, and what not to change first."
---
# SRDF/S — Escalation

<div class="kb-summary">
How to get help with SRDF/S, what to send, and what not to change first.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Tell the incident lead" {shape: rectangle}
s2: "Contact Dell Support" {shape: rectangle}
s3: "Agree who controls the link repair" {shape: rectangle}
s4: "Send the results from both sites" {shape: rectangle}
s5: "Get approval before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "If an app is down or data may be wrong, get help now"
    Tell the incident lead and contact Dell Support. **Don't wait to collect logs.** If lives
    or safety are at risk, follow your emergency plan first.

## Contact Dell Support

1. Use [Dell Support](https://www.dell.com/support) or the details in **your contract**.
   Don't use phone numbers, severity levels or response times from old pages.
2. Say it involves **SRDF/S**, and whether apps have stopped or data may be lost. Give both
   array IDs, the versions and the SRDF setup. Say if it's **Metro**, because it works
   differently.
3. Contact the network, host and recovery teams if they're involved. **Agree who decides when
   a link can be repaired.**
4. Ask who owns the case and when you'll hear back.

## What to Send

| Information | Details |
|---|---|
| **What's affected** | Apps, hosts, sites, groups and pairs |
| **Copies** | Which hosts can write to each one, how old its data is, and which one the owner trusts |
| **Status** | Modes, states and errors from **both arrays**. If you can't check a side, say it's **unknown** |
| **Automatic settings** | Consistency, domino, autolink recovery, link limbo and skew |
| **Links and actions** | When links failed or returned, plus every command and change |
| **Protection** | Protected copies and separate backups, including when they expire |

Don't put passwords or keys in the case. Have an approved administrator watch every step of
any remote session. Use the [diagnostic steps](diagnostics.md).

## What Not to Do

Get approval from the incident lead and advice from Dell before you:

- Repair a link, or change its automatic settings
- Suspend, resume, establish, restore, split, swap, fail over or fail back
- Change modes, skew, consistency protection or device states, or **make R1 ready**
- Skip prompts or use force
- Change host access, or link, restore or delete a copy
- Write to, format or repair a disk

**The incident lead may need to act quickly to prevent harm.** If they do, record who
approved it, when, and what was known about **both copies**.

---

## See also

- [SRDF/S — Diagnostics](../diagnostics/)
- [SRDF/S — Common Issues](../common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
