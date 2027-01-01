---
description: "VCF 9.0 hardening: certificates, passwords, backups, SSO and health checks, from Broadcom's documentation."
tags:
  - security
  - vcf
  - vmware

---
# VCF — Hardening

<div class="kb-summary">
Hardening VCF 9.0 based on Broadcom's guide: CA-signed certificates with automatic renewal, a common password policy with regular updates, an external SFTP backup target with strong SSH algorithms, single sign-on through Identity Broker, and regular sos certificate and NTP checks.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page had settings we couldn't find in Broadcom's documents; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "CA-signed certs"
n_b: "Password policy"
n_c: "External SFTP\nbackups"
n_d: "sos checks"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Configure a CA and replace self-signed certificates; turn on automatic renewal.
2. Apply one password policy across accounts and update passwords through VCF Operations, not on the components.
3. Use an external SFTP backup target with SHA-2 SSH algorithms (FIPS mode has a stricter list).
4. Use VCF Identity Broker for single sign-on.
5. Run `./sos --certificate-health` and `./sos --ntp-health` regularly ([Health Checks](../operations/health-checks.md)).
6. Track password expiry: SDDC Manager's local accounts expire after 365 days by default.

---

## See also

- [VMware Cloud Foundation — Access Control](../access-control/)
- [VMware Cloud Foundation — Authentication](../authentication/)
- [VCF — Health Checks](../../operations/health-checks/)
