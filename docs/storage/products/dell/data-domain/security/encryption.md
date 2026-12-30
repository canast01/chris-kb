---
tags:
  - dell
  - security
description: "What to decide before you turn on encryption on Dell PowerProtect Data Domain, and how to protect the keys."
---
# Data Domain — Encryption

<div class="kb-summary">
What to decide before you turn on encryption, and how to keep the keys safe.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Encryption](../../../../../assets/storage-dell-data-domain-security-encryption.svg)

## Before you begin

- **Access:** make sure a second administrator can sign in before you change any sign-in or security setting
- **Approval:** follow your change process, and include the backup and security teams
- **Way back:** write down the current settings first
- **Test:** try it on a system that isn't in production if you can

---

!!! danger "Never destroy the file system to turn on encryption"
    This page used to say that systems with existing data had to have their file system destroyed. **That would delete all the backups on the system.** Don't follow that advice. Before turning on encryption, ask Dell Support how it affects existing data on your exact DD OS version, and make sure the keys are backed up and can be recovered. This is a general safety rule, not a Dell procedure.

## Before you turn it on

Ask Dell support these questions for your exact DD OS version:

- What happens to backups that are already on the system?
- Does it affect replication or Cloud Tier?
- Do you need a license or a restart?
- Which key managers are supported?

## Protect the keys

**If you lose the keys, you lose every backup they protect.**

- Keep a copy of the keys away from the Data Domain
- Limit who can manage them, and keep a record
- Test that you can recover them before you rely on them
- Don't change or remove a key manager without Dell support

## Data on the network

Encryption on disk doesn't protect data on the network. Ask Dell and your backup vendor how to encrypt DD Boost and replication traffic, and test the effect on speed.

## Failed or old disks

Ask Dell how returned disks are handled, and get it in writing. **Don't destroy keys to wipe a system** until the backup, legal and security teams confirm that nobody needs the data.

## Removed from this page

The encryption commands, key rotation steps and FIPS claims had no source. For FIPS, look up your exact version in the [NIST list of validated modules](https://csrc.nist.gov/projects/cryptographic-module-validation-program).

---

## See also

- [Data Domain — Hardening](../hardening/)
- [Data Domain — Authentication](../authentication/)
- [Data Domain — Access Control](../access-control/)
