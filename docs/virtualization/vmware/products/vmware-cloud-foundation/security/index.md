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

```mermaid
flowchart LR
    I["Identity provider"] --> B["VCF Identity Broker"] --> F["Fleet components"]
    O["VCF Operations"] --> P["Passwords,<br/>certificates"]
```

## Pages

- [Authentication](authentication.md): Identity Broker and single sign-on models
- [Access Control](access-control.md): accounts and password permissions
- [Encryption](encryption.md): certificates and certificate authorities
- [Hardening](hardening.md): checklist
