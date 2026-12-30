---
tags:
  - dell
  - security
description: "Who should have access to Dell PowerProtect Data Domain, and how to review it."
---
# Dell Data Domain Access Control

<div class="kb-summary">
How to decide who gets access, and how to review it.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain Access Control](../../../../../assets/storage-dell-data-domain-security-access-control.svg)

## Before you begin

- **Access:** make sure a second administrator can sign in before you change any sign-in or security setting
- **Approval:** follow your change process, and include the backup and security teams
- **Way back:** write down the current settings first
- **Test:** try it on a system that isn't in production if you can

---

## Rules

- Give people the lowest role that lets them do their job
- Use named accounts, not shared ones
- Give each backup application its own DD Boost user
- Keep the person who controls retention lock separate from the person who runs backups

## Review access

1. List the accounts in DD System Manager.
2. Ask each account's owner whether it's still needed.
3. Find out what uses an account **before** you change or remove it.

!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.
---

## See also

- [Data Domain — Authentication](../authentication/)
- [Data Domain — Hardening](../hardening/)
- [Data Domain — Encryption](../encryption/)
