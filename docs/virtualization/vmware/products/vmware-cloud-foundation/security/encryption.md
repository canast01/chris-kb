---
description: "VCF 9.0 certificates: viewing, certificate authorities, CA-signed replacement and automatic renewal, plus vSAN encryption, from Broadcom's documentation."
tags:
  - security
  - vcf
  - vmware
---
# VCF — Encryption

<div class="kb-summary">
Certificates in VCF 9.0: view certificates and alerts in VCF Operations (Fleet Management > Certificates), configure a Microsoft CA or OpenSSL, then replace certificates or turn on automatic renewal; management components support only Microsoft CA.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Certificate changes affect connections between components; plan a window.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Fleet Management >\nCertificates"
n_b: "Configure CA"
n_c: "Replace or\nauto-renew"
n_a -> n_b
n_b -> n_c
```

## Certificates

1. In VCF Operations, **Fleet Management > Certificates**; choose VCF Management or a VCF Instance or domain.
   **Certificate Alerts** lists problems.
2. **Configure CA**: Microsoft CA (management and instance components) or OpenSSL on SDDC Manager (instance components
   only). For Microsoft CA, prepare the CA, check connectivity and keep time in sync with SDDC Manager.
3. Replace certificates with CA-signed or external CA-signed certificates, or set up automatic renewal.
4. VCF Operations can also take a custom web certificate (.pem) in its administration interface at `/admin`.

## Data Encryption

vSAN supports data-in-transit encryption between hosts and data-at-rest encryption with an external KMS or vCenter's
key provider.

---

## See also

- [VCF — Hardening](../hardening/)
- [VCF — Health Checks](../../operations/health-checks/)
