---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what not to do when you contact Dell support about Data Domain."
---
# Dell Data Domain — Escalation

<div class="kb-summary">
When to contact Dell support, what to collect, and what not to do while you wait.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain — Escalation](../../../../../assets/storage-dell-data-domain-troubleshooting-escalation.svg)

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- Have the serial number and a Dell Support account
- Tell the incident lead and the backup team
- Don't change anything else while you collect the facts

---

## Contact Dell straight away if

- The file system isn't running
- More than one disk has a problem
- Data may have been deleted by mistake
- The system is almost full
- An upgrade failed

## Collect the facts

!!! warning "These commands haven't been checked against Dell's guide"
    We don't have Dell's *DD OS Command Reference Guide* yet. The commands here are meant to only show information. Check each one in the guide for your exact DD OS version first. If it isn't in the guide, don't run it.

```bash
system show version
system show serialno
filesys status
filesys show space
alerts show current
disk show state
replication status
```

Write down:

- When it started, and when it last worked
- What changed in the day before
- Which backups are affected
- What you've already tried

## Open the case

1. Sign in to [Dell Support](https://www.dell.com/support) and find the system by its serial number.
2. Describe the problem and what it affects. Pick the severity that matches Dell's own descriptions.
3. If backups or data are at risk, **phone Dell as well**. Use the number on Dell's site for your country.
4. Upload files only through Dell's secure upload.

The phone number, response times and support levels that were here had no source. Check your own support contract.

## What not to do

| Don't | Why |
|---|---|
| Turn on a file system that has stopped | It may have stopped to protect the data |
| Pull a disk before Dell confirms which one | The wrong one can lose data |
| Resync or recreate replication | It can overwrite the only good copy |
| Try a failed upgrade again | It can make the problem worse |
| Delete backups to free space | You may need them, and the space isn't freed straight away |

---

## Verify resolution

- Dell has confirmed the cause and the fix
- There are no new alerts
- A test backup and a test restore worked

---

## See also

- [Data Domain — Diagnostics](../diagnostics/)
- [Data Domain — Common Issues](../common-issues/)
