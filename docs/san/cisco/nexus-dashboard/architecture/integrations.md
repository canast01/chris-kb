---
tags:
  - architecture
  - san
description: "Connect Nexus Dashboard to sign-in servers, syslog, Splunk, mail, Kafka, vCenter and CyberArk, and what each one can send."
---
# Cisco Nexus Dashboard — Integrations

<div class="kb-summary">
What Nexus Dashboard can connect to, and what it can send there.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
i: "Sign-in:\nLDAP, Entra ID"
v: "CyberArk,\nvCenter"
n: "Nexus\nDashboard"
o: "Syslog,\nSplunk"
m: "Mail,\nSNMP"
k: "Kafka,\nwebhook"
i -> n
v -> n
n -> o
n -> m
n -> k
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** adding a server can send data out of your company. Get approval first
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## Where Alerts and Logs Can Go

| Server | What it can receive |
|---|---|
| **Syslog** | Anomalies, advisories, conformance |
| **Splunk** (native) | Audit logs, anomalies, advisories |
| **Splunk** (external) | Audit logs only |
| **Mail** | Anomalies, advisories, conformance |
| **SNMP** | Anomalies about the system only |
| **Kafka** | Anomalies, advisories, conformance |
| **Webhook** | Anomalies and advisories, for each fabric |

An **anomaly** is a problem that it found. An **advisory** is a notice from Cisco about your equipment.

1. Add the server in **Admin > System Settings**, under remote streaming servers
2. For each fabric: **Manage > Fabrics**, select it, then **Actions > Edit fabric settings > External streaming**
3. **Send a test, and check that it arrives.** An empty inbox can also mean that sending is broken

More: [System settings](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/working-with-system-settings.html).

!!! note "Is it there for SAN fabrics?"
    Cisco's excerpts describe external streaming for LAN and ACI fabrics. For SAN fabrics, check the menu on your own system. SAN alarms have their [own policies](../operations/alerts.md#san-alarms).

## Sign-in

It works with LDAP, RADIUS, TACACS and, from 4.2.1, Microsoft Entra ID with a second step. See [Authentication](../security/authentication.md).

## Passwords From CyberArk

From 4.3.1, it can read the passwords for MDS switches from CyberArk. You enter a **credential store key** and no password. See [Creating SAN fabrics](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/creating-editing-san-fabrics.html).

## vCenter

With vCenter added, the topology also shows hosts and virtual machines. This is optional, and uses port 443. **Give it a read-only account.**

## Scripts

Nexus Dashboard has a REST API. Look at it on your own cluster, at `https://nd.example.com/help-center/swagger/`. See [Scripts](../operations/scripts.md).

## Slack

From 4.2.1, it can send alerts to Slack. See [Cisco's integrations page](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-421/working-with-integrations.html). **Alerts contain switch names and addresses**, so use a private channel, and ask your security team first.

## See also

- [Alerts](../operations/alerts.md)
- [Ports](ports.md)
- [Hardening](../security/hardening.md)
