---
tags:
  - architecture
  - san
description: "Connect Brocade SANnav 3.0.x to email, SIEM, SNMP tools, login servers, vCenter and scripts, using its supported settings."
---
# Brocade SANnav — Integrations

<div class="kb-summary">
Connect SANnav to email, log tools, login servers, vCenter and scripts.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: right
w: "Switches"
s: "SANnav"
e: "Email"
l: "Log or SNMP tool"
a: "Scripts"
w -> s: "Alerts and data"
s -> e: "Alerts and reports"
s -> l: "Forwarding"
a -> s: "REST API"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login with Read & Write rights for the feature
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Don't change the server's own syslog settings"
    Older versions of this page did that with SSH. It only sends **Linux** messages, not the SAN alerts. Use SANnav's own forwarding instead.

## Connections

| Connect to | Where to set it up |
|---|---|
| Email | **SANnav > Services > SANnav Email Setup**. See [Set Up Email Alerts](../operations/procedures.md#set-up-email-alerts) |
| Log tool (SIEM) or SNMP tool | **SANnav > Fault Management > SNMP and Syslog Management > Forwarding** |
| Login server | **SANnav > Security > SANnav Authentication and Authorization**. See [Authentication](../security/authentication.md) |
| vCenter | SANnav's **vCenter Discovery**. It needs port 443 |
| Scripts | The REST API. See [Scripts](../operations/scripts.md) |
| Webhooks | SANnav can send alerts to a web address. See Broadcom's [user guide](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v23746853/webhook-management.html) |

## Forward Alerts to a Log Tool

1. Open **Forwarding** and choose **+**
2. Choose **Syslog** or **SNMP Trap**. For SNMP, add the login on the **Forwarding Credentials** tab first
3. Enter the address and port, and add rules for what to send
4. Save, then send a test from a switch

- **Forwarded syslog isn't encrypted.** Keep it on a protected network
- Syslog messages from switches only go to syslog tools, and SNMP alerts only go to SNMP tools
- If SANnav is down, nothing is forwarded. For important switches, also send logs **straight from the switch**. See [Fabric OS integrations](../../fabric-os/architecture/integrations.md)

## Verify

- A test alert reaches each tool
- Someone gets a message when SANnav itself stops, from a tool **outside** SANnav

## See also

- [Brocade SANnav — How It Works](how-it-works.md)
- [Brocade SANnav — Ports](ports.md)
- [Brocade SANnav — Design Standards](design-standards.md)
