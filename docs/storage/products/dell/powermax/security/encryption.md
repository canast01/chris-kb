---
tags:
  - dell
  - security
description: "Dell PowerMax Data at Rest Encryption: what it protects, key management options, and checking status with symcfg list -v, from Dell's SE 10.5 guide."
---
# PowerMax — Encryption

<div class="kb-summary">
Data at Rest Encryption (D@RE) on Dell PowerMax: hardware-based back-end AES-XTS 256-bit encryption of every configured drive, with an embedded or external key manager, and how to check its status with symcfg list -v, from Dell's Solutions Enabler 10.5 guide.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Encryption](../../../../../assets/storage-dell-powermax-security-encryption.svg)

## Before you begin

<!-- b1-pm2 -->
Facts come from the Data at Rest Encryption section of Dell's **Solutions Enabler 10.5 Array Controls and Management
CLI User Guide**, which points to the **PowerMax Family Product Guide** for more detail.

## What D@RE Does

- Hardware-based, on-array, **back-end** encryption, using AES-XTS 256-bit encryption in the I/O modules
- **All configured drives** are encrypted, including spares and drives with no provisioned volumes
- It protects data when drives are removed from the array; destroying the key makes the data on a drive unreadable,
  so drives can be reused or retired safely
- According to Dell, it works with all array features and doesn't degrade performance

D@RE is back-end encryption; protect data travelling over the SAN and replication links separately.

## Key Management

| Option | Notes from the guide |
|---|---|
| Embedded key manager | Internal to the array |
| External key manager | Qualified with RSA Data Protection Manager; with Solutions Enabler 9.1 or later on PowerMaxOS 5978_Q219SR or later, it can be managed without a Dell engineer |

On PowerMaxOS 5978.221.221 or lower, encryption is turned on by Dell during installation and can't be turned on or
off with Solutions Enabler.

## Check the Status

```text
symcfg list -sid <SymmID> -v
```

In the output, **Data at Rest Encryption** shows `Enabled`, or `N/A` if the array doesn't support it.

## Verify

- `symcfg list -sid <SymmID> -v` shows Data at Rest Encryption as Enabled
- Key manager details are recorded with your security documentation

---

## See also

- [Powermax — Hardening](../hardening/)
- [Powermax — Authentication](../authentication/)
- [Powermax — Access Control](../access-control/)
