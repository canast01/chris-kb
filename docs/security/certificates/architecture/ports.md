---
tags:
  - certificates
  - networking
  - pki
  - ports
  - security
description: "Firewall ports for AD CS enrollment, CRL and OCSP checks, Let's Encrypt and Active Directory."
---
# Certificates / PKI — Ports and Network Requirements

<div class="kb-summary">
Which ports to open for requesting certificates, checking if they are revoked, and Let's Encrypt.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
c: "Clients"
ca: "Issuing CA"
w: "Web server\nCRL and CA files"
dc: "Domain controllers"
c -> ca: "135 and 49152-65535"
c -> w: "80"
ca -> dc: "Active Directory"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** someone who can change the firewall
- **Changes:** open only what you use. Give the exact source and destination
- **Names:** replace anything in `<angle_brackets>` with your own value

## Enrollment with AD CS

| Port | From | To | For |
|---|---|---|---|
| TCP 135 | Clients in the domain, admin computers | Issuing CA | Finds the right port (RPC) |
| TCP 49152–65535 | The same | Issuing CA | Requests and management (RPC) |
| TCP 443 | Clients of the web services | Server with these services | Only if you use CEP, CES or Web Enrollment |
| TCP 80 or 443 | Network devices | NDES server | Only if you use SCEP |

Autoenrollment uses **RPC, not HTTPS**. If only 443 is open, it doesn't work. See [Microsoft's port list](https://learn.microsoft.com/troubleshoot/windows-server/networking/service-overview-and-network-port-requirements).

The CA is also a normal member of the domain. So it needs the usual [Active Directory ports](../../../compute/windows-server/active-directory/architecture/ports.md) to the domain controllers.

## Checking if a Certificate Is Revoked

| Port | From | To | For |
|---|---|---|---|
| TCP 80 | **Everyone** who uses your certificates | The web server in the CDP and AIA links | CRL and CA files |
| TCP 80 | The same | OCSP server | Only if your certificates have an OCSP link |
| TCP 389 | Computers in the domain | Domain controllers | If your certificates have `ldap` links |
| TCP 80 | Servers with a way out | Public CAs | For public certificates |

These links use `http` on purpose. The files are signed, and with `https` you'd need a certificate to check a certificate.

**To see the real links**, look in a certificate:

```bash
openssl x509 -in <certificate>.pem -noout -ext crlDistributionPoints,authorityInfoAccess
```

## Let's Encrypt

| Port | From | To | For |
|---|---|---|---|
| TCP 443 | Your server | `acme-v02.api.letsencrypt.org` | Requests and renewals |
| TCP 80 | **The whole internet** | Your server | HTTP check. It can't use another port |
| TCP 443 | The whole internet | Your server | Only for the TLS-ALPN check |
| TCP and UDP 53 | The whole internet | Your public DNS servers | All checks |

Let's Encrypt [doesn't publish its addresses](https://letsencrypt.org/docs/integration-guide/), and they change. A rule for a few addresses or countries will break renewals. If you can't open port 80, use the DNS check.

## Verify

From a client in the domain:

```powershell
Test-NetConnection <issuing-ca-host> -Port 135
certutil -config "<issuing-ca-host>\<ca-name>" -ping
certutil -verify -urlfetch <certificate>.cer
```

From Linux. This downloads the CRL and shows its dates:

```bash
curl -fsS -m 10 -o ca.crl "http://<crl-link>"
openssl crl -in ca.crl -noout -issuer -lastupdate -nextupdate
```

A good answer from `curl` alone isn't enough. An old CRL also downloads fine.

## See also

- [Integrations](integrations/index.md)
- [Venafi ports](../../products/venafi/architecture/ports.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
