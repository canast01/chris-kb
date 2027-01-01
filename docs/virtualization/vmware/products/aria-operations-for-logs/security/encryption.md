---
description: "Aria Operations for Logs encryption: custom certificates, TLS syslog and API ports, FIPS 140-2 and Thrift over SSL, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - security
  - vmware

---
# Aria Operations for Logs — Encryption

<div class="kb-summary">
Encryption in VMware Aria Operations for Logs 8.18: custom SSL certificates for the web interface and ingestion, TLS ports for syslog and the Ingestion API, and FIPS 140-2 mode, which also turns on Thrift over SSL between nodes.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Certificate and FIPS settings need a Super Admin user. Once turned on, FIPS can't be turned off.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 18
(* <-> *)[*].style.font-size: 18
n_s: "Sources"
n_l: "Nodes"
n_u: "Users"
n_l2: "Other nodes"
n_s -> n_l: "TLS: 1514, 6514, 9543"
n_u -> n_l: "HTTPS 443"
n_l -> n_l2: "Thrift over SSL\n(with FIPS)"
```

## Certificates

Install a custom certificate in **Configuration > SSL**, as Broadcom's "Install a Custom SSL Certificate" describes.
Agents reject self-signed certificates unless configured otherwise.

## Encrypted Ingestion

Send syslog over TLS on 1514 or 6514, and API traffic on 9543.

## FIPS

**Configuration > General > FIPS Mode** turns on FIPS 140-2 (Security Level 1). It also turns on Thrift over SSL between
nodes, which you can turn on separately as well. FIPS can't be turned off afterwards.

---

## See also

- [Aria Ops for Logs — Hardening](../hardening/)
- [Aria Operations for Logs — Health Checks](../../operations/health-checks/)
