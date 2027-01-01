---
description: "Superna Eyeglass ports: web interface 443, OneFS API 8080, SSH 22, SMB 445, websockets 2011/2012, DNS, NTP, SMTP and phone-home, from Superna's installation guide."
tags:
  - superna-eyeglass
  - dell
  - networking
  - firewall
  - ports
  - DR

---
# Superna Eyeglass — Ports

<div class="kb-summary">
The network ports Superna Eyeglass Disaster Recovery Edition needs, from Superna's installation guide: 443 for the web interface, 8080 and 22 to PowerScale, 445 for AD sign-in, websockets on 2011 and 2012, and DNS, NTP, SMTP and phone-home.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Firewall Table

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_b: "Admin browser"
n_e: "Eyeglass"
n_p: "PowerScale"
n_o: "DNS, NTP, mail,\npatches, phone-home"
n_b -> n_e: "443 (80 redirects), 2011, 2012, 22"
n_e -> n_p: "8080 API, 22 SSH, 445 SMB"
n_e -> n_o: "53, 123, 25, 80, 443"
```

| Port | From → to | Purpose |
|---|---|---|
| TCP 443 | Browser → Eyeglass | Web interface (port 80 only redirects to 443) |
| TCP 2011, 2012 | Browser → Eyeglass | Websockets for live updates |
| TCP 22 | Admin → Eyeglass | SSH |
| TCP 8080 (TLS 1.2) | Eyeglass → PowerScale | OneFS REST API, with the service account |
| TCP 22 | Eyeglass → PowerScale | OneFS CLI over SSH |
| TCP 445 | Eyeglass → PowerScale | SMB, for AD sign-in through the cluster |
| UDP 53 | Eyeglass → DNS servers | Name resolution, and checking dual DNS delegation |
| UDP 123 | Eyeglass → NTP | Time (use the clusters' NTP source) |
| TCP 25 | Eyeglass → mail server | Alarm email |
| TCP 80 | Eyeglass → openSUSE mirrors | Weekly OS patches |
| TCP 443 | Eyeglass → internet | Phone-home and log upload |

Allow ICMP too: without it, Superna notes the MTU can fall to 536 bytes. Earlier versions of this page put the web
interface on 8081 and listed LDAP and Kerberos ports that aren't in Superna's table.

## Source

[Superna installation guide](https://docs.superna.io/dellcyber/disasterrecovery/installation_guide/)

---

## See also

- [Superna Eyeglass — Architecture](../how-it-works/)
- [Dell PowerScale — Ports](../../../dell/powerscale/architecture/ports.md)
- [Dell PowerScale — Ports](../../../dell/powerscale/architecture/ports.md)
