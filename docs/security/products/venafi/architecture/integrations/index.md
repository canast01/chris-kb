---
tags:
  - architecture
  - security
description: "What Venafi (Trust Protection Foundation) connects to: certificate authorities, Kubernetes, Vault, Terraform, ServiceNow and syslog."
---
# Venafi — Integrations

<div class="kb-summary">
What can Venafi connect to, and what does each connection need?

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform)*
</div>

```d2
direction: right

u: "People and tools:\nKubernetes, Vault,\nTerraform"
v: "Venafi server:\nchecks the rules"
c: "Certificate authority:\nMicrosoft, DigiCert"
t: "Servers and\nload balancers"
s: "Log system"

u -> v: ask for a certificate
v -> c: send the request
c -> v: signed certificate
v -> t: install it
v -> s: events
```

**The names have changed.** You may see all of these for the same product:

| Old name | Newer names |
|---|---|
| Venafi Trust Protection Platform (TPP) | [Trust Protection Foundation](https://docs.venafi.com/26.1/important-considerations) |
| TLS Protect Datacenter | Certificate Manager, Self-Hosted |
| Venafi as a Service, TLS Protect Cloud | Certificate Manager, SaaS. Now also [Next-Gen Trust Security](https://www.paloaltonetworks.com/network-security/next-gen-trust-security/certificate-manager) |

The maker's name changed too: first Venafi, then CyberArk, and now the guides say Palo Alto Networks.

## What it connects to

| Connects to | How | Good to know |
|---|---|---|
| Microsoft AD CS | [CA template](https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/cco-CATemplates-managing.php) | For internal certificates. Enterprise and standalone CAs work |
| DigiCert CertCentral | [CA template](https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/r-DigiCert-CATempObjSettings-tpp.php) | For public certificates |
| Entrust | Moved to Sectigo | Since 26.1, *Entrust Certificate Services* isn't its own CA any more. See [the changes](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php) |
| Kubernetes | [cert-manager issuer](https://cert-manager.io/docs/configuration/venafi) | Needs an access token with `certificate:manage` |
| HashiCorp Vault | [Venafi plugin for Vault](https://github.com/Venafi/vault-pki-backend-venafi) | Vault passes the request to Venafi, so your rules still count |
| Terraform | [`Venafi/venafi` provider](https://registry.terraform.io/providers/Venafi/venafi/latest/docs) | Use an access token. User name and password are outdated |
| ServiceNow | Script in an [Adaptable Log channel](https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/c-drivers-AdaptableLog-PSscript-example.php) | The vendor's example opens an incident when a certificate is about to expire |
| Log system (SIEM) | [Syslog channel](https://docs.venafi.com/Docs/currentSDK/TopNav/Content/Logging/c-logging-sysLogChannelConfig-tpp.php) | Formats: CEF, JSON or BSD. Times are in UTC |

Check your exact version in the [list of supported products](https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/r-drivers-SysReq-supportedIntegrations.php).

## Before you begin

1. **Make one service account for each connection.** Then you can turn off one without breaking the others
2. **Give it only one policy folder.** For Terraform and cert-manager that is the `zone`
3. **Use a token, and note when it ends.** An expired token is an easy thing to miss
4. **Trust the server's certificate** with a CA file. Never turn the check off
5. **Test it in a test folder** with a certificate that nobody uses

## Syslog with TLS

Look at the field **Host** in the syslog channel. The certificate of the log server needs a *Subject Alternative Name* that fits:

| Version | What the certificate must have |
|---|---|
| 26.2 and newer | **Exactly what is in *Host*:** the DNS name if you typed a name, or the IP address if you typed an address |
| Before 26.2 | The **IP address**, even if you typed a name |

A certificate with **both** works in all versions. So change it **before** you upgrade, or the logs stop. See the [vendor's page](https://docs.venafi.com/Docs/current/TopNav/Content/Logging/c-logging-sysLogChannelConfig-tpp.php).

## It doesn't work

| Problem | Check first |
|---|---|
| Requests fail for one CA | The CA service account, its password, and whether the CA is up |
| Kubernetes certificates stay "not ready" | The token, and the `zone` in the issuer |
| Terraform gets "unauthorized" | The token has ended, or lacks `certificate:manage` |
| No events in the log system | After an upgrade to 26.2: [the certificate](#syslog-with-tls). Otherwise the notification rule: it must point to the syslog channel |

More help: [Common Issues](../../troubleshooting/common-issues/index.md) and [Authentication](../../security/authentication/index.md).
