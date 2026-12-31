---
tags:
  - dell-aiops
  - dell
  - networking
  - firewall
  - ports
  - monitoring
description: "Firewall ports for Dell AIOps (formerly CloudIQ) and Secure Connect Gateway 5.x: into the gateway, out to Dell, and for remote support."
---
# Dell AIOps — Ports and Network Requirements

<div class="kb-summary">
The firewall ports you need to send data to Dell AIOps, mostly through Dell Secure Connect Gateway.

*Applies to: Dell AIOps (formerly CloudIQ), Secure Connect Gateway 5.x*
</div>

```d2
direction: right
sys: "Storage systems"
sw: "vCenter and switches"
col: "Dell AIOps Collector"
adm: "Admin's browser"
gw: "Secure Connect Gateway"
dell: "Dell's servers"
web: "Dell AIOps web page"
sys -> gw: "9443"
col -> sw: "reads"
col -> gw: "sends"
adm -> gw: "5700"
gw -> dell: "443 and 8443"
adm -> web: "443"
```

!!! warning "Old versions of this page only listed port 443"
    That isn't enough if you use a gateway. If you built firewall rules from the old CloudIQ page, check them against these tables **and** Dell's guide for your version.

## Out from the Gateway to Dell

| Port | To | Used for |
|---|---|---|
| **443** TCP | Dell's core and global servers (below) | Registration, alerts, uploads and remote support |
| **8443** TCP | The same servers | Remote support and keeping lists in step |
| 990 TCP | Dell | Optional: a backup way to send alerts if 443 fails |

**Core servers:** `esrs3-core.emc.com` and `esrs3-coredr.emc.com`.
**Global access servers:** a numbered list that starts with `esr3gduprd01.emc.com`. Get the full list from the support matrix for your version, because the gateway needs them all.

**Don't decrypt this traffic** in a proxy or firewall. The gateway then can't trust the connection.

## Into the Gateway

| Port | From | Used for |
|---|---|---|
| **5700** TCP | Admin computers only | The gateway's web page |
| **9443** TCP | Storage systems | Registration, alerts and heartbeats |
| 5701 to 5704 TCP | Systems the gateway collects from | Collected data |
| 162 UDP | Systems that send SNMP alerts | Alerts, mostly from servers and switches |

## From the Gateway to Your Network

| Port | To | Used for |
|---|---|---|
| 22 TCP | Storage systems | Remote support by command line |
| 443 TCP, and 80 on some systems | Storage systems | Remote support by web page. Some types use other ports |
| 25 TCP | Your email server | Emails from the gateway |
| 8443 TCP, or 8888 without encryption | Policy Manager | Remote access rules. **Use 8443** |

## The Collector

The Collector reads vCenter with a read-only account, and Connectrix and PowerSwitch through their REST API. The documents we used **don't give the port numbers**, so check Dell's Collector guide. Put its virtual machine on a management network that reaches only what it needs.

## Without a Gateway

Some systems can connect straight to Dell. They then need the way out to Dell themselves. The servers and ports depend on the product, so use **that product's** guide.

## Your Browser

| Port | To |
|---|---|
| 443 TCP | `aiops.dell.com`. The older address was `cloudiq.dell.com` |

## Verify

Run this from the gateway's network. It only opens and closes connections.

```bash
nc -vz esrs3-core.emc.com 443
nc -vz esrs3-core.emc.com 8443
nc -vz esrs3-coredr.emc.com 443
nc -vz esrs3-coredr.emc.com 8443
```

Then, from the storage network:

```bash
nc -vz <gateway> 9443
```

An open port doesn't prove that data arrives. Check the system's **Last Contact Time** in Dell AIOps too.

!!! note "Where these facts come from"
    Dell's *Secure Connect Gateway 5.x* guides (excerpts and a copy of the support matrix) and Dell's white paper H15691. Screens change between versions, so check Dell's guide for yours. Nothing here was run on a real gateway.

## See also

- [Deploy](../deploy/index.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Secure Connect Gateway](../../secure-connect-gateway/index.md)
