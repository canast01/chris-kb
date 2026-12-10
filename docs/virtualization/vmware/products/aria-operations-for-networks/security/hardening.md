---
description: "Aria Operations for Networks 6.14 hardening checklist: certificates, sign-in, roles, SSH, support tunnel and backups, from Broadcom's documentation."
tags:
  - aria-networks
  - security
  - vmware
---
# Aria Operations for Networks — Hardening

<div class="kb-summary">
Hardening Aria Operations for Networks 6.14 based on Broadcom's guide: a CA-signed UI certificate, data source certificate validation, LDAPS or vIDM sign-in with least-privilege roles, SSH off when not needed, the support tunnel off by default, and regular backups.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page edited nginx files directly; that isn't documented and has been removed.

```mermaid
flowchart LR
    A["CA-signed cert"] --> B["LDAPS or vIDM"] --> C["Least-privilege roles"] --> D["SSH and tunnel off"]
```

## Checklist

1. Apply a CA-signed UI certificate with `custom-cert`.
2. Turn on data source certificate validation.
3. Use LDAPS or VMware Identity Manager; give most users Member or Auditor.
4. Change the `consoleuser` and support passwords from their setup values (`modify-password`).
5. Use `ssh-service` to turn SSH off when you don't need it.
6. Leave the support tunnel off unless support asks.
7. Schedule configuration backups and alert on failures.

---

## See also

- [Aria Operations for Networks — Access Control](../access-control/)
- [Aria Operations for Networks — Authentication](../authentication/)
- [vRNI Health Checks](../../operations/health-checks/)
