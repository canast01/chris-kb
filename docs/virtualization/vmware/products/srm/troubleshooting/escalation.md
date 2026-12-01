---
tags:
  - srm
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to get help with a Site Recovery Manager (SRM) problem, what to send, and what not to change first."
---
# SRM — Escalation

<div class="kb-summary">
How to get help with a Site Recovery Manager (SRM) problem, what to send, and what not to change first.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Tell the incident lead" {shape: rectangle}
s2: "Open a support case" {shape: rectangle}
s3: "Check VM copies at both sites" {shape: rectangle}
s4: "Send logs" {shape: rectangle}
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

!!! danger "Don't retry a failed real recovery without expert help"
    Find out which VM copies are running at **both sites**. Ask your incident lead and
    Broadcom Support before you retry, cancel, clean up or reprotect. If lives or safety
    are at risk, follow your emergency plan first.

This page is general incident advice. Links show where product details come from.

## Contact Support

1. Tell your incident lead. They decide what the business needs to recover first.
2. Open a case in the [Broadcom Support portal](https://support.broadcom.com/). Use the
   product, severity and contact options shown for **your contract**.
3. If it's urgent, call the number in the portal or your contract. **Don't use phone
   numbers or response times from old pages.**
4. If storage is involved, open a case with the **array vendor** too. Give each company
   the other's case number.
5. Don't wait for every log before you report a real recovery problem. Send what you have,
   then add the rest.

## What to Send

| Information | Details |
|---|---|
| **What's affected** | Test or real recovery, what's down, and how many VMs |
| **VM copies** | Which copies are running at each site, and which has the latest data |
| **The failure** | Plan name, failed step, exact error and time, including the time zone |
| **Versions** | SRM, vCenter, ESXi and replication. For arrays, the array and SRA too |
| **What changed** | Recent changes, and everything you've done since the failure |
| **Logs** | Bundles from **both sites**. Use the [log steps](diagnostics.md#step-2-collect-logs-from-both-sites) |

Check logs for sensitive details, and only upload them to the support case.

!!! warning "Never share passwords"
    Don't put passwords, tokens or keys in a case, chat or email. If Support needs access,
    have an approved administrator run the session and watch every step.

## What Not to Do

Get advice from your incident lead and the right vendor before you:

- Retry, cancel, clean up or reprotect a failed recovery
- Power VMs on or off, or remove them
- Delete disks, snapshots, replicas or placeholders
- Change the recovery plan, SRA, site pair or certificates
- Change array replication or make a replica writable
- Restart SRM, vCenter or replication services

**The incident lead may need to act quickly to prevent harm.** Record who approved each
action, when, and which copies were running.

## If Support Is Slow to Respond

1. Update the case with what's affected now and what you need decided.
2. Ask for the case to be escalated, using the options in your contract.
3. Ask your account team for help if you have one. Record who you spoke to and when.

---

## See also

- [SRM — Diagnostics](../diagnostics/)
- [SRM — Common Issues](../common-issues/)

## Verify resolution

- The incident lead has confirmed which VM copies are in use, and the old ones can't be used by mistake
- Both sites show the site pair connected, with no new errors
- Replication is healthy, and the latest replica time is acceptable
- App owners have checked their apps and data
- Protection is working in the right direction
- If a test is approved, it follows the [safe test steps](../operations/procedures.md#safe-recovery-test). Don't start a test or recovery just to prove that a fix worked
