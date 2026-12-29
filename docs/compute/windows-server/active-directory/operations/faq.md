---
tags:
  - windows
  - faq
  - operations
description: "Short answers about Active Directory: domain controllers, functional levels, passwords, the Recycle Bin, trust errors and backups."
---
# Active Directory — Frequently Asked Questions

<div class="kb-summary">
Short answers about domain controllers, passwords, the Recycle Bin and backups.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Two or more DCs"
b: "Daily backups"
c: "Daily health check"
a -> b
b -> c
```

DC means domain controller.

## General

**Q: How many domain controllers do I need?**
A: At least two in every domain, on different hosts. If you have only one and it fails, nobody can log in.

**Q: How do I see the functional level?**
A: Run `Get-ADDomain | Select-Object DomainMode` and `Get-ADForest | Select-Object ForestMode`.

**Q: Why is there no 2019 or 2022 functional level?**
A: Microsoft didn't make one. Those versions use the 2016 level. The next one is 2025. See [Raise the functional level](install-upgrade.md#raise-the-functional-level).

## Configuration

**Q: Should passwords expire?**
A: Microsoft and NIST no longer recommend regular expiry for people's passwords. Use long passwords, block known bad ones and add a second factor. Some rules you must follow may still require expiry, so ask your security team.

**Q: Can one group have stricter password rules?**
A: Yes, with a [fine-grained password policy](procedures.md#set-stricter-password-rules-for-a-group).

**Q: What should service accounts use?**
A: A group managed service account (gMSA). AD changes its password by itself. See [Service accounts](../security/authentication.md#service-accounts).

## Operations

**Q: How do I replace an old domain controller?**
A: Add a new one, check it, move the roles, then remove the old one. See [Replace the DCs](install-upgrade.md#replace-the-dcs).

**Q: Can I take a snapshot of a domain controller before a change?**
A: Don't rely on it. Microsoft says not to restore a DC from a snapshot. Take a [system state backup](backup-restore.md#back-up-a-dc).

## Troubleshooting

**Q: "The trust relationship between this workstation and the primary domain failed". Do I have to rejoin the domain?**
A: Usually not. See [The trust relationship failed](../troubleshooting/common-issues.md#the-trust-relationship-failed).

**Q: Why does an account keep getting locked?**
A: Something still uses the old password, often a phone, a service or a saved login. See [An account keeps locking](../troubleshooting/common-issues.md#an-account-keeps-locking).

**Q: An old app stopped working after the July 2026 updates. Why?**
A: It may need RC4, an old kind of Kerberos encryption that domain controllers no longer use by default. See [Kerberos and RC4](../security/encryption.md#kerberos-and-rc4).

## Backup and Recovery

**Q: How often should I back up?**
A: Every day, on at least two DCs in each domain.

**Q: Can I bring back one deleted user?**
A: Yes, if the Recycle Bin was on before the user was deleted. See [Bring back a deleted object](backup-restore.md#bring-back-a-deleted-object).

## See also

- [Active Directory — Operations](index.md)
- [Active Directory — Troubleshooting](../troubleshooting/index.md)
