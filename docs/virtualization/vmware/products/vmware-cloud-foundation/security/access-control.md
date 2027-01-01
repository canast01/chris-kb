---
description: "VCF 9.0 access control: managed accounts, password permissions, local SDDC Manager accounts and password rules, from Broadcom's documentation."
tags:
  - security
  - vcf
  - vmware
---
# VCF — Access Control

<div class="kb-summary">
Accounts and permissions in VCF 9.0: VCF Operations manages passwords for management components (fleet management, Automation, Identity Broker, Operations and its add-ons) and instance components (ESX, NSX, vCenter, SDDC Manager backup password), with Fleet Management permissions for password tasks.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Administrator"
n_p: "Fleet Management:\nPasswords:Manage"
n_a: "Update, Remediate"
n_u -> n_p
n_p -> n_a
```

## Managed Accounts

| Scope | Components |
|---|---|
| VCF Management | Fleet management, VCF Automation, VCF Identity Broker, VCF Operations, for logs, for networks |
| VCF Instance or domain | ESX, NSX Manager, vCenter, SDDC Manager (backup password only) |

## Permissions and Local Accounts

- Password remediation needs **Fleet Management: Passwords:Manage** and **Passwords:View**.
- SDDC Manager's local `vcf` and `root` accounts are managed in the OS, with a default expiry of 365 days.
- Broadcom recommends one common password policy across accounts; its default rules include a maximum length of 20,
  mixed case, a number and a special character, and no dictionary words or palindromes.

---

## See also

- [VMware Cloud Foundation — Authentication](../authentication/)
- [VCF — Hardening](../hardening/)
