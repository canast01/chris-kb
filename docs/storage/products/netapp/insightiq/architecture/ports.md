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

```mermaid
flowchart LR
    B["Browsers"] -->|"8000 in"| I["InsightIQ"]
    I -->|"8080 out"| P["PowerScale"]
    I -->|"53, 389/636, 3268/3269,<br/>88, 25/587, 9443 out"| O["Other services"]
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
