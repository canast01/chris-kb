---
tags:
  - cisco
  - mds
  - san
  - networking
  - firewall
  - ports
description: "Firewall port reference for Cisco MDS 9000 Series SAN switches. Covers management access (SSH, HTTPS, Telnet), SNMP, NTP, AAA (TACACS+ and RADIUS), and..."
---
# Cisco MDS — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Cisco MDS 9000 Series SAN switches. Covers management access (SSH, HTTPS, Telnet), SNMP, NTP, AAA (TACACS+ and RADIUS), and Cisco DCNM/Nexus Dashboard Fabric Controller integration. Fibre Channel frame traffic is not IP-based.

*Applies to: Cisco MDS NX-OS 9.x / MDS 9000*
</div>
![Cisco MDS — Ports and Network Requirements](../../../../assets/san-cisco-mds-architecture-ports.svg)

## Before you begin

- MDS management uses the dedicated mgmt0 port (Ethernet) — separate from all FC ports
- Telnet (port 23) should be disabled — SSH only in production
- TACACS+ (port 49) is preferred over RADIUS for Cisco device admin auth — provides per-command accounting
- FC fabric traffic (ISL, FSPF routing, FLOGI, zoning) is not TCP/IP and requires no firewall rules

---

## Inbound — Admin Access

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 22 | TCP | Jump hosts, DCNM, Nexus Dashboard | SSH — NX-OS CLI (primary management) |
| 443 | TCP | Admin browsers, DCNM | HTTPS — NX-API REST and Device Manager UI |
| 80 | TCP | Legacy Device Manager | HTTP — redirect to 443 (disable if not needed) |
| 23 | TCP | Legacy tooling (disable) | Telnet — disabled in production |
| 161 | UDP | DCNM, Nexus Dashboard, monitoring | SNMP polling |

---

## Outbound — Switch to External Services

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 162 | UDP | SNMP trap receiver / DCNM | SNMP traps (hardware events, FC port changes) |
| 514 | UDP | Syslog server | NX-OS syslog event forwarding |
| 123 | UDP | NTP servers | Time synchronisation |
| 25 | TCP | SMTP relay | Email alerts (optional) |

---

## AAA Authentication — TACACS+ and RADIUS

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 49 | TCP | TACACS+ server | TACACS+ authentication, authorisation, and per-command accounting |
| 1812 | UDP | RADIUS server | RADIUS authentication (fallback or alternative to TACACS+) |
| 1813 | UDP | RADIUS server | RADIUS accounting |

---

## Cisco DCNM / Nexus Dashboard Fabric Controller

Cisco DCNM (Data Center Network Manager) or Nexus Dashboard Fabric Controller manages MDS switches:

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 22 | TCP | DCNM / NDFC server | MDS mgmt IP | SSH — device management and configuration |
| 161 | UDP | DCNM / NDFC server | MDS mgmt IP | SNMP polling for inventory and telemetry |
| 443 | TCP | DCNM / NDFC server | MDS mgmt IP | NX-API REST (MDS 9.2.1+) |

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | Admin browsers | DCNM / NDFC server | DCNM web UI and REST API |
| 22 | TCP | Jump hosts | DCNM / NDFC server | SSH — DCNM appliance management |

---

## Cisco Call Home (Optional)

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | tools.cisco.com | Smart Call Home — support phone-home |
| 25 | TCP | SMTP relay | Call Home email notifications |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin clients | MDS mgmt IP | 22, 443 | SSH and HTTPS |
| DCNM / NDFC | MDS mgmt IP | 22, 161 UDP, 443 | Management and monitoring |
| MDS | SNMP receiver / DCNM | 162 UDP | SNMP traps |
| MDS | Syslog server | 514 UDP | Event log |
| MDS | TACACS+ | 49 TCP | Admin auth (preferred) |
| MDS | NTP | 123 UDP | Time sync |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test SSH to MDS
ssh admin@<mds-mgmt-ip> show version

# From admin workstation — test HTTPS
curl -s -o /dev/null -w "%{http_code}" https://<mds-mgmt-ip>/

# From MDS CLI — test NTP reachability
show ntp status

# From MDS CLI — test SNMP trap destination
show snmp trap

# From monitoring server — test SNMP polling
snmpget -v2c -c <community> <mds-mgmt-ip> 1.3.6.1.2.1.1.1.0

# From DCNM server — test switch SSH connectivity
ssh admin@<mds-mgmt-ip> show topology
```


```text title="Expected output"
Cisco MDS9148S Multilayer Fabric Switch
Software version: 8.4(2b)
System uptime is 127 days 14 hours 23 minutes
Kernel uptime is 127 days 14 hours 18 minutes
Last reset at 2024-01-15 09:42:15 +00:00

200

NTP enabled: Yes
NTP synchronized: Yes
NTP stratum: 2
Reference clock: 10.50.12.8 (ntp.corp.local)
Last update: 1247 seconds ago

Trap Host IP Address          Community    Port   Version
10.60.45.22                    public       162    v2c
10.60.45.23                    public       162    v2c

SNMPv2-MIB::sysDescr.0 = STRING: "Cisco MDS 9148S Multilayer Fabric Switch, NX-OS Software Release 8.4(2b)"

Topology Information for MDS9148S (Serial: FOX2412A1B2C)
  Connected Switches: 4
  ISL Ports Active: 8
  E_Port Channels: 2
  F_Port Count: 48
  Expansion Module: Not present
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh: connect to host <mds-mgmt-ip> port 22: Connection refused` | Verify SSH is enabled on the MDS with `config t` → `ssh server enable` and confirm the management IP is reachable via ping. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `SNMP request timed out` | Confirm the SNMP community string matches the MDS configuration with `show snmp community` and verify the monitoring server has network connectivity to the management IP. |
---

## See also

- [Cisco MDS — Architecture](../how-it-works/)
- [Cisco MDS — Operations](../../operations/)
- [Cisco Nexus Dashboard — Ports](../../nexus-dashboard/architecture/ports.md)
- [Brocade FOS — Ports](../../../brocade/fabric-os/architecture/ports.md)
