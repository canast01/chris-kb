---
tags:
  - architecture
  - san
description: "The TCP and UDP ports that Cisco MDS switches use for management, and what to open in the firewall. Storage traffic uses none of them."
---
# Cisco MDS — Ports

<div class="kb-summary">
What to open in the firewall for a Cisco MDS switch.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
a: "Admin computers"
n: "Nexus Dashboard"
m: "Switch: mgmt0"
s: "Servers for sign-in,\ntime and logs"
a -> m: "SSH 22"
n -> m: "SSH 22, SNMP 161"
m -> n: "traps 2162"
m -> s: "49, 123, 6514"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


**Storage traffic doesn't use IP ports.** It runs over Fibre Channel. This page is about the management port, `mgmt0`, and about FCIP.

## To the Switch

| Port | Used for | Open it to |
|---|---|---|
| 22 TCP | SSH, SCP and SFTP | Admin computers, Nexus Dashboard |
| 161 UDP | SNMP | Monitoring, Nexus Dashboard |
| 8443 TCP | NX-API over HTTPS. Only after `feature nxapi` | Your automation server |
| 8080 TCP | NX-API over HTTP. **Keep it closed** | Nobody |
| 23 TCP | Telnet. Off by default. **Keep it off** | Nobody |

Up to 8.2(1), NX-API over HTTPS used port 443.

## From the Switch

| Port | Used for |
|---|---|
| 6514 TCP | Logs over TLS |
| 514 UDP | Logs in plain text |
| 162 UDP | SNMP traps, the usual port |
| 2162 UDP | SNMP traps to Nexus Dashboard |
| 123 UDP | Time (NTP) |
| 53 UDP and TCP | DNS |
| 49 TCP | TACACS+ |
| 1812 and 1813 UDP | RADIUS |
| 389 or 636 TCP | LDAP, or LDAP over TLS |
| 22 TCP | Backups to a server with SCP or SFTP |

The ports for NX-API, logs and Nexus Dashboard come from Cisco's guides. The others are the standard ports for each service. Your servers may use different ones.

## Between Sites

FCIP carries Fibre Channel over an IP network. Its standard ports are **3225 and 3226 TCP**. Check yours with `show running-config`. Only the two FCIP addresses should reach each other.

## Limit Access to mgmt0

The switch already has a hidden filter on `mgmt0` that blocks most ports. For your own filter, see [Hardening](../security/hardening.md#2-limit-who-can-reach-the-switch). The safest place to filter is the firewall in front of the management network.

## Test a Port

From an admin computer:

```text
nc -vz <switch> 22
```

`succeeded` or `open` means that the port answers. **This only tests TCP.** For UDP services such as SNMP and logs, check that the data arrives.

## See also

- [Integrations](integrations.md)
- [Hardening](../security/hardening.md)
- [Nexus Dashboard — Ports](../../nexus-dashboard/architecture/ports.md)
