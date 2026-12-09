---
tags:
  - dell
  - security
description: "Dell VPLEX encryption: data at rest on the back-end arrays, SSH and HTTPS management, the inter-cluster IPsec VPN, and certificate commands (security list-certificates, renew, web-configure), from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Encryption

<div class="kb-summary">
Encryption with Dell VPLEX: VPLEX passes data through to back-end arrays, so data at rest is encrypted by the arrays; management traffic uses SSH and HTTPS; and the clusters of an IP-connected Metro are joined by an IPsec VPN set up with VPLEX certificates. Commands come from Dell's GeoSynchrony 6.2 SP2 CLI guide.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Encryption](../../../../../assets/storage-dell-vplex-security-encryption.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Certificate changes can break Unisphere access and the VPN between clusters; plan them
with Dell.

## Data at Rest

The CLI guide doesn't describe VPLEX encrypting data itself. Data at rest is protected by the **back-end arrays'**
encryption (for example PowerMax or Unity data-at-rest encryption). Check with each array's administrator that the
LUNs you claim into VPLEX are on encrypted storage, and that the array's keys are backed up. See the
[PowerMax](../../powermax/index.md) and [Unity](../../unity/index.md) sections.

## Management Traffic

- **SSH** to the management server or MMCS for the CLI
- **HTTPS** for Unisphere for VPLEX
- Don't change SSH or web server settings by hand; use the VPLEX commands and Dell's guidance

## Certificates

| Task | Command |
|---|---|
| List certificates and whether they're valid | `security list-certificates` |
| Renew all certificates | `security renew-all-certificates` |
| Create a subject file for new certificates | `security create-certificate-subject` |
| Create a CA or host certificate | `security create-ca-certificate`, `security create-host-certificate` |
| Import a host certificate (for example one your CA signed) | `security import-host-certificate` |
| Apply certificates to the web server | `security web-configure` (after importing the CA and host certificates and keys) |

## Inter-Cluster VPN (Metro)

`security ipsec-configure` configures the IPsec VPN between the management servers: it backs up and rewrites the
IPsec configuration, enables the IPsec service and starts the VPN. Before it, the CA and host certificates must be
created on the first cluster (`security create-ca-certificate`, `security create-host-certificate`). Check the VPN
with `vpn status`. The VPN is normally set up by EZ-Setup (`configuration system-setup`).

## Verify

- `security list-certificates` shows valid certificates, none close to expiry
- `vpn status` shows the VPN up (Metro)
- Unisphere for VPLEX loads over HTTPS without certificate errors

---

## See also

- [Vplex — Hardening](../hardening/)
- [Vplex — Authentication](../authentication/)
- [Vplex — Access Control](../access-control/)
