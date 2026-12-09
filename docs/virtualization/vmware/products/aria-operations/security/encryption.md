---
description: "Aria Operations encryption: custom certificate requirements, internal certificate renewal, cloud proxy certificates and FIPS, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - security
  - vmware

---
# Aria Operations — Encryption

<div class="kb-summary">
Certificates and encryption in VMware Aria Operations 8.18: default and custom web certificates (PEM, leaf first, with key and chain), internal certificates renewed at upgrade, cloud proxy certificate replacement, and FIPS mode.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["Custom web<br/>certificate (PEM)"] --> O["Aria Operations"]
    B["Internal certs<br/>renewed at upgrade"] --> O
    C["cprc-cli -rc"] --> P["Cloud proxy"]
```

## Custom Web Certificate

You can upload one during the first node's setup or later. The file must:

- Contain the leaf certificate first, then the private key and all issuing certificates.
- Use PEM encoding throughout (not PFX, PKCS12, PKCS7 or DER).

## Other Certificates

- Since 8.6, internal certificates are renewed at each upgrade, with a new 5-year root CA. This doesn't change custom
  certificates.
- Replace a cloud proxy's self-signed certificate with `cprc-cli -rc` (KB 89583); check with `cprc-cli -cs`.

## FIPS

FIPS can be turned on at first deployment or on a running cluster, and `cprc-cli -fm` turns it on for a cloud proxy.

---

## See also

- [Aria Operations Security Hardening](../hardening/)
- [Aria Operations Health Checks](../../operations/health-checks/)
