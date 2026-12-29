---
tags:
  - brocade
  - fabric-os
  - san
  - networking
  - firewall
  - ports
description: "Firewall port reference for Brocade Fabric OS (FOS) SAN switches. Covers management access (SSH, HTTPS, Telnet), SNMP monitoring, RADIUS/LDAP..."
---
# Brocade Fabric OS — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Brocade Fabric OS (FOS) SAN switches. Covers management access (SSH, HTTPS, Telnet), SNMP monitoring, RADIUS/LDAP authentication, and NTP. Fibre Channel frame traffic is not IP-based and requires no firewall rules.

*Applies to: Fabric OS 9.x (Brocade / Broadcom)*
</div>
![Brocade Fabric OS — Ports and Network Requirements](../../../../assets/san-brocade-fabric-os-architecture-ports.svg)

## Before you begin

- All management traffic uses the dedicated Ethernet management port (eth0) — physically separate from FC ports
- Telnet (port 23) is disabled by default in FOS 9.x and should remain disabled — use SSH exclusively
- FC fabric traffic (ISL, zone enforcement, FLOGI, FSPF) is Fibre Channel protocol, not TCP/IP — no firewall rules apply
- HTTPS (443) is used for the Web Tools GUI and REST API in FOS 9.x+

---

## Inbound — Admin Access to Switch Management Port

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 22 | TCP | Jump hosts, SANnav, admin workstations | SSH — FOS CLI (primary management method) |
| 443 | TCP | Admin browsers, SANnav, Brocade Network Advisor | HTTPS — Web Tools UI and REST API |
| 23 | TCP | Legacy tooling (disable) | Telnet — disabled by default in FOS 9.x; keep closed |
| 161 | UDP | SNMP monitoring systems | SNMP polling (GET/GETBULK) |

---

## Outbound — Switch to External Services

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 162 | UDP | SNMP trap receiver / SANnav | SNMP traps (hardware events, port state changes) |
| 514 | UDP | Syslog server | FOS syslog event forwarding |
| 123 | UDP | NTP servers | Time synchronisation — required for log timestamps and certificate validity |
| 25 | TCP | SMTP relay | Email alerts (RASlog events) |

---

## Authentication — RADIUS and LDAP

When RADIUS or LDAP/LDAPS is configured for admin authentication:

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 1812 | UDP | RADIUS server | RADIUS authentication (RFC 2865) |
| 1813 | UDP | RADIUS server | RADIUS accounting |
| 389 | TCP | LDAP server / Active Directory DC | LDAP — admin user lookup |
| 636 | TCP | LDAP server / Active Directory DC | LDAPS (recommended) |

---

## SANnav to Switch Communication

SANnav (Brocade SAN management platform) uses SSH to manage switches:

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 22 | TCP | SANnav server | Switch management IP | SSH — SANnav CLI access for monitoring and config |
| 443 | TCP | SANnav server | Switch management IP | REST API for FOS 9.x features |
| 161 | UDP | SANnav server | Switch management IP | SNMP polling by SANnav |
| 162 | UDP | Switch management IP | SANnav server | SNMP traps to SANnav |

---

## Inbound — SANnav Admin Access

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | SANnav web UI and REST API |
| 22 | TCP | Jump hosts | SANnav server SSH (OS access) |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin clients | Switch mgmt IP | 22, 443 | SSH and HTTPS |
| SANnav | Switch mgmt IP | 22, 443, 161 UDP | Management and monitoring |
| Switch mgmt IP | SANnav / SNMP receiver | 162 UDP | SNMP traps |
| Switch mgmt IP | Syslog server | 514 UDP | Event log forwarding |
| Switch mgmt IP | NTP server | 123 UDP | Time sync |
| Switch mgmt IP | RADIUS / LDAP | 1812 UDP, 636 TCP | Authentication |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test SSH to switch
ssh admin@<switch-mgmt-ip>

# From admin workstation — test HTTPS (Web Tools)
curl -s -o /dev/null -w "%{http_code}" https://<switch-mgmt-ip>/

# From switch CLI — test NTP
tsclockserver --show

# From switch CLI — show the syslog servers
syslogadmin --show -ip

# From switch CLI — test SNMP (from switch perspective)
snmpconfig --show snmpv3

# From monitoring server — test SNMP polling
# The passwords go in ~/.snmp/snmp.conf, not in the command
snmpget -v3 -u <username> -l authPriv -a SHA-512 -x AES-256 <switch-mgmt-ip> 1.3.6.1.2.1.1.1.0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## See also

- [Brocade FOS — Architecture](how-it-works.md)
- [Brocade FOS — Operations](../operations/index.md)
- [Brocade SANnav — Ports](../../sannav/architecture/ports.md)
