---
tags:
  - dell
  - security
description: "Sign-in rules for Dell PowerProtect Data Domain: directory sign-in, emergency account, passwords and DD Boost users."
---
# Data Domain — Authentication

<div class="kb-summary">
How people and backup software should sign in to Data Domain.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Authentication](../../../../../assets/storage-dell-data-domain-security-authentication.svg)

## Before you begin

- **Access:** make sure a second administrator can sign in before you change any sign-in or security setting
- **Approval:** follow your change process, and include the backup and security teams
- **Way back:** write down the current settings first
- **Test:** try it on a system that isn't in production if you can

---

!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

## People

- Use your company directory if your DD OS version supports it. Dell's guide has the steps
- Keep the clocks in sync. Active Directory sign-in fails if the time is too far off
- Keep one local emergency account. Store its password in a vault, and test it regularly
- **Don't turn off local sign-in until directory sign-in has been tested** and you have another way in

## Passwords

Follow your company's password policy. This page used to say 14 characters in one place and 12 in another, so check what's really set on your systems.

## Backup software

DD Boost users are for backup software, not people. Use one for each application, named `ddboost-<backup tool>`.

Before you change a DD Boost password, find **every** system that uses it. See [Backup software can't sign in](../operations/common-issues.md#backup-software-cant-sign-in).

## Sign-in logs

Send the logs to your central log system, and look for:

- Many failed sign-ins
- Sign-ins from unexpected places
- Use of the emergency account outside an approved change

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md)

---

## See also

- [Data Domain — Access Control](../access-control/)
- [Data Domain — Hardening](../hardening/)
- [Data Domain — Encryption](../encryption/)
