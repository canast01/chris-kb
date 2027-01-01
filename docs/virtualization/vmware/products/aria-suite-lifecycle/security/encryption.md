---
description: "Aria Suite Lifecycle encryption: certificates in the Locker, certificate replacement and FIPS, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - security
  - vmware

---
# Aria Suite Lifecycle — Encryption

<div class="kb-summary">
Certificates in VMware Aria Suite Lifecycle 8.18: the Locker stores and generates certificates for the products it manages, and can replace them as a day-2 action; FIPS settings are also exposed through the API.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Replacing a product's certificate restarts its services; plan a window.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Generate or import\ncertificate in Locker"
n_b: "Replace on product\n(day-2 action)"
n_c: "Check product\nand trust"
n_a -> n_b
n_b -> n_c
```

## Certificates

- The **Locker** holds certificates: generate a CSR, generate a certificate, or import one signed by your CA
  ("Manage certificates" in the guide).
- Replace a product's certificate from its environment card. Lifecycle also manages its own appliance certificate.
- Watch **Notifications** for certificates that are about to expire.

## FIPS

The API reference includes `/lcm/locker/api/fips` for FIPS mode settings; see your appliance's API documentation.

---

## See also

- [Aria Suite Lifecycle — Hardening](../hardening/)
- [Aria Suite Lifecycle — Health Checks](../../operations/health-checks/)
