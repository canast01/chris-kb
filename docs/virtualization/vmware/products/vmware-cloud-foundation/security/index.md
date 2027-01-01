---
description: "VCF 9.0 security overview: Identity Broker and SSO models, accounts and passwords, certificates and hardening, from Broadcom's documentation."
tags:
  - security
  - vcf
  - vmware

---
# VCF — Security

<div class="kb-summary">
Security for VCF 9.0: VCF Identity Broker connects an identity provider for single sign-on across the fleet, VCF Operations manages passwords and certificates for management and instance components, and local appliance accounts have their own expiry rules.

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
n_i: "Identity provider"
n_b: "VCF Identity Broker"
n_f: "Fleet components"
n_o: "VCF Operations"
n_p: "Passwords,\ncertificates"
n_i -> n_b
n_b -> n_f
n_o -> n_p
```

## Pages

- [Authentication](authentication.md): Identity Broker and single sign-on models
- [Access Control](access-control.md): accounts and password permissions
- [Encryption](encryption.md): certificates and certificate authorities
- [Hardening](hardening.md): checklist
