---
tags:
  - architecture
  - san
description: "How servers and storage sign in to a Brocade fabric, where to find their WWNs, and how SANnav, SNMP and log servers connect."
---
# Fabric OS — Integrations

<div class="kb-summary">
How devices sign in to the fabric, where to find their WWNs, and which tools connect to a switch.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```mermaid
sequenceDiagram
    participant H as Server port
    participant S as Switch
    participant N as Name server
    participant A as Storage port
    H->>S: FLOGI: sign in to the fabric
    S-->>H: Your address
    H->>N: Register, then ask for storage
    N-->>H: Only the ports in your zones
    H->>A: PLOGI and PRLI: sign in to the storage
    A-->>H: OK, ask for your volumes
```

**Every step needs the one before.** So a server that can't see its storage is checked in the same order: port, sign-in, zone, and then the array.

## Servers and Storage

You need the **WWPN** (address of one port) for a zone. You find it on the device, or with `nsshow` on the switch when it has signed in.

| Device | Where |
|---|---|
| ESX | `esxcli storage san fc list` |
| Linux | `cat /sys/class/fc_host/host*/port_name` |
| Windows | `Get-InitiatorPort` |
| ONTAP | `network interface show -fields wwpn` |
| FlashArray | `pureport list`, or the *Health* page |
| PowerMax | Unisphere, in the details of the director port |

**ONTAP:** use the address of the **LIF**, and not the one of the physical port. LIFs can move between ports.

**Replication** between arrays (SRDF, SnapMirror or others over Fibre Channel) gets its **own zones**, without server ports.

Then follow [Add a Zone](../operations/procedures.md#add-a-zone).

## Tools That Connect to the Switch

| Tool | What it does | Steps |
|---|---|---|
| **SANnav** | Broadcom's own management: overview, alerts, zoning | [Add a Fabric](../../sannav/operations/procedures.md#add-a-fabric) |
| **SNMP** version 3 | Alerts to your monitoring | [SNMPv3](../security/encryption.md#snmpv3) |
| **Log server** | Keeps messages and changes | [Log Server](../security/hardening.md#log-server) |
| **Central sign-in** | LDAP, RADIUS or TACACS+ | [Add a Login Server](../security/authentication.md#add-a-login-server) |

Cisco's DCNM and NDFC are for Cisco switches. Broadcom replaced the older *Brocade Network Advisor* with SANnav.

## See also

- [How It Works](how-it-works.md)
- [Ports](ports.md)
- [Procedures](../operations/procedures.md)
