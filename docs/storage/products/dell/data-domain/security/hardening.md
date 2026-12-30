---
tags:
  - dell
  - security
description: "A security checklist for Dell PowerProtect Data Domain."
---
# Data Domain — Hardening

<div class="kb-summary">
A checklist to make Data Domain harder to attack. These are general rules. Use Dell's security guide for the exact settings.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Hardening](../../../../../assets/storage-dell-data-domain-security-hardening.svg)

## Before you begin

- **Access:** make sure a second administrator can sign in before you change any sign-in or security setting
- **Approval:** follow your change process, and include the backup and security teams
- **Way back:** write down the current settings first
- **Test:** try it on a system that isn't in production if you can

---

!!! danger "Setup and change commands removed: don't use saved copies"
    Nobody had checked them against a Dell guide, and our own pages gave different versions of the same command, so some had to be wrong. On a backup system, a wrong command can stop backups, lock data or lose it. Use Dell's guide for your exact DD OS version, or DD System Manager, and make **one approved change at a time**.

## Checklist

| Area | What to do |
|---|---|
| Version | Run a supported DD OS version. See the [release notes](../release-notes.md) |
| Network | Allow management access only from your admin network |
| Accounts | Change the first password. Use named accounts with the lowest role that works |
| Protocols | Turn off what you don't use, **after** the backup team confirms that no job needs it |
| Certificates | Use a certificate from your own CA |
| Monitoring | Use SNMPv3 if you use SNMP, and never put its password in a command |
| Logs | Send them to a central log system |
| Deletion | Use [retention lock](../architecture/design-standards.md#retention-lock) where the data owners agree |
| Encryption | Decide before the first backup. See [Encryption](encryption.md) |

!!! danger "Don't turn off several protocols at once"
    The old page turned off SMB, the tape library and NFS in one block. Pasting it could have **stopped backups**. If someone used it, check with the backup team that every job still works.

## Security scans

- Agree on the time with the backup team, and avoid backup hours
- Fix problems by upgrading DD OS, not with your own changes to the system

---

## See also

- [Data Domain — Authentication](../authentication/)
- [Data Domain — Access Control](../access-control/)
- [Data Domain — Encryption](../encryption/)
