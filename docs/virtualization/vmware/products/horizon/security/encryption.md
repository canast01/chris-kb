---
description: "Horizon 8 encryption: Connection Server certificates, vdm friendly name, Blast and PCoIP gateways, vCenter certificates and cipher suites, from Omnissa's documentation."
tags:
  - horizon
  - security
  - vmware
---
# Horizon — Encryption

<div class="kb-summary">
TLS certificates and ciphers in Omnissa Horizon 8: replace each Connection Server's self-signed certificate with a CA-signed one (Friendly name vdm, with private key) on every server in the pod, use CA-signed vCenter certificates, and restrict cipher suites with Group Policy.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Certificate changes affect client connections; plan a window.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "CA-signed cert\nwith private key"
n_b: "Import to Windows\ncomputer store"
n_c: "Friendly name\nvdm"
n_d: "Repeat on every\nConnection Server"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Connection Server Certificates

- The installer creates a self-signed certificate. Replace it with a CA-signed certificate in production.
- Import it into the Windows local computer store with its private key, set the **Friendly name** to `vdm`, and import
  the root and intermediate certificates if the server doesn't already trust them. Do this on every Connection Server
  in the pod.
- The Blast Secure Gateway uses the Connection Server's certificate; the PCoIP Secure Gateway has its own, which can be
  replaced.
- Newer versions can also import `.pem` or `.pfx` certificates through Certificate Management in Horizon Console.
- Use CA-signed certificates on vCenter before adding it in production.

## Cipher Suites

Omnissa documents setting **SSL Cipher Suite Order** by Group Policy (Computer Configuration > Policies >
Administrative Templates > Network > SSL Configuration Settings) to a list of ECDHE and DHE AES suites; in FIPS mode,
list GCM suites only.

---

## See also

- [Horizon — Hardening](../hardening/)
- [VMware Horizon — Health Checks](../../operations/health-checks/)
