---
description: "Aria Operations for Networks 6.14 encryption: TLS, custom UI certificates and certificate validation, from Broadcom's documentation."
tags:
  - aria-networks
  - security
  - vmware

---
# Aria Operations for Networks — Encryption

<div class="kb-summary">
Encryption in Aria Operations for Networks 6.14: TLS 1.2 and 1.3, a custom UI certificate applied with the custom-cert CLI command, data source certificate validation with manual acceptance, and LDAPS for directory sign-in.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["custom-cert copy"] --> B["custom-cert apply"] --> C["custom-cert display"]
```

## Certificates

- **UI certificate:** in the CLI, `custom-cert copy` (scp), `custom-cert apply`, `custom-cert display`;
  `custom-cert remove` reverts it.
- **Data source certificates:** **Configure Security Certificate Validation** checks the certificates of data sources;
  accept a changed certificate manually on the data source.
- **vIDM and LDAP certificates:** accept them manually when prompted.

## Protocols

TLS 1.2 and 1.3. Use LDAPS (`ldaps://`) for directory sign-in.

---

## See also

- [vRNI Security Hardening](../hardening/)
- [vRNI Health Checks](../../operations/health-checks/)
