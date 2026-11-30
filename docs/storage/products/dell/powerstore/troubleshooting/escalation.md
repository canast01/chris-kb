---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to get help with a PowerStore problem, what to send, and what not to change first."
---
# PowerStore — Escalation

<div class="kb-summary">
How to get help with a PowerStore problem, what to send, and what not to change first.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Tell the incident lead" {shape: rectangle}
s2: "Contact Dell Support" {shape: rectangle}
s3: "Find what is affected" {shape: rectangle}
s4: "Send evidence securely" {shape: rectangle}
s5: "Get approval before a risky change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

This is general incident advice. Follow your company's incident plan and support contract.

!!! danger "If hosts have lost storage, get help now"
    Tell the incident lead and contact Dell Support. **Don't wait for a support bundle.** If
    lives or safety are at risk, follow your emergency plan first.

## Contact Dell Support

1. Use [Dell Support](https://www.dell.com/support) or the details in **your contract**.
   **Don't use phone numbers, severity levels or response times from old pages.**
2. Give the exact model, service tag and version. Say **what's down and how many systems
   are affected**.
3. Check whether a case is already open. If you aren't sure, **call Support**. Don't assume
   Dell was contacted automatically.
4. If it's urgent, call using your contract's details. Ask who owns the case and when you'll
   hear back.
5. If hosts, networks or other products are involved, contact those teams or vendors too.
   Share the case numbers.

## What to Send

| Information | Details |
|---|---|
| **What's affected** | Apps, hosts, volumes, sites, and whether data may be wrong |
| **The problem** | Exact errors, alerts, start time and time zone |
| **The array** | Model, service tag, version, and the state of its nodes and hardware |
| **Replication or Metro** | Session IDs, roles, states, witness, and **which hosts can write** |
| **Changes** | Recent changes, and every action since the problem started |
| **Recovery** | The latest tested backup, and which copies the owner trusts |
| **Evidence** | The [status results and support bundle](diagnostics.md), including failed checks |

!!! warning "Never share passwords"
    Don't put passwords, tokens or keys in a case, email or chat. Have an approved
    administrator run any remote session and watch every step.

## What Not to Do

Get approval from the incident lead and advice from Dell Support before you:

- Restart or power off a node, or remove a drive
- Delete a volume, snapshot or clone, or empty the Recycle Bin
- Change host access, or format, mount or write to a volume to test it
- Pause, resume, fail over, reprotect or promote replication or Metro
- Retry or force an upgrade
- Turn off support connections or certificate checks

**The incident lead may need to act quickly to prevent harm.** Record who approved each
action, when, and which copies and hosts were active.

## If You Need More Help

1. Update the case with what's affected now and the decision you need.
2. Ask to escalate it using the options in **your contract**.
3. Ask your Dell account team for help if you have one. Record who you spoke to and when.

---

## See also

- [PowerStore — Diagnostics](../diagnostics/)
- [PowerStore — Common Issues](../common-issues/)

## Verify resolution

- The apps and data are correct, and the **app owners agree**
- **Every host** has the paths it should to both nodes, and they all work
- Replication and Metro are healthy on **every array involved**
- There are no new alerts, and no check failed or left anything out
- Separate backups still work, and the changes have been recorded

**Don't mount or write to a volume just to prove that a fix worked.** It could be in use, or
be the wrong copy. If a test is needed, use an approved test volume.
