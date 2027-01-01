---
description: "Dell InsightIQ 6.4 ports from Dell's installation guide: 8000 inbound for the web interface, 8080 to OneFS, plus DNS, LDAP, AD, Kerberos, WinRM, SMTP and 9443 outbound."
tags:
  - insightiq
  - dell
  - networking
  - firewall
  - ports
  - monitoring

---
# Dell InsightIQ — Ports

<div class="kb-summary">
Network ports for Dell InsightIQ 6.4, from the required-ports table in Dell's installation guide: the web interface on 8000 inbound, OneFS on 8080, and outbound DNS, LDAP, Active Directory, Kerberos, WinRM, SMTP and Dell connectivity ports.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Required Ports

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_b: "Browsers"
n_i: "InsightIQ"
n_p: "PowerScale"
n_o: "Other services"
n_b -> n_i: "8000 in"
n_i -> n_p: "8080 out"
n_i -> n_o: "53, 389/636, 3268/3269,\n88, 25/587, 9443 out"
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Earlier versions of this page gave 443 for the web interface; Dell's guide gives 8000.

| Port | Service | Direction | Use |
|---|---|---|---|
| 8000 | API gateway (HTTPS) | Inbound | InsightIQ web interface |
| 8080 | OneFS | Outbound | Connecting to PowerScale |
| 53 | DNS | Outbound | Name resolution |
| 389 / 636 | LDAP / LDAPS | Outbound | LDAP users |
| 3268 / 3269 | AD Global Catalog / over TLS | Outbound | Active Directory authentication and searches |
| 88 | Kerberos | Outbound | Directory binds |
| 5985 / 5986 | WinRM HTTP / HTTPS | Outbound | Active Directory machine password tasks |
| 9389 | AD Web Services | Outbound | Active Directory cmdlets |
| 25 / 587 | SMTP | Outbound | Email |
| 9443 | Dell backend connectivity | Outbound | Telemetry, if Connectivity Services are enabled |

## Notes From the Guide

- **Port 5001** must be open and unused for the installation to succeed.
- InsightIQ doesn't use outbound TCP 80, so you can block it.
- For File System Analytics, the **PowerScale cluster** needs ports 111, 300, 302, 304 and 2049 open, and NFS on.

---

## See also

- [Dell InsightIQ — Architecture](../how-it-works/)
- [Dell PowerScale — Ports](../../../dell/powerscale/architecture/ports.md)
- [NetApp ONTAP — Ports](../../ontap/architecture/ports.md)
