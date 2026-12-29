---
tags:
  - architecture
  - san
description: "FabricOS integrations: DCNM and Brocade Network Advisor connectivity, SANnav management platform pairing, vCenter plugin registration, and syslog targets."
---
# FabricOS — Integrations

<div class="kb-summary">
FabricOS integrations: DCNM and Brocade Network Advisor connectivity, SANnav management platform pairing, vCenter plugin registration, and syslog targets.

*Applies to: Brocade FOS 9.x*
</div>
![FabricOS — Integrations](../../../../assets/san-brocade-fabric-os-architecture-integrations.svg)

---

## FC Login Sequence (FLOGI / PLOGI / PRLI)

```mermaid
sequenceDiagram
    participant HBA as Host HBA (N_Port)
    participant Switch as Brocade Switch (F_Port)
    participant NS as Name Server
    participant Storage as Storage Target

    Note over HBA,Switch: Link comes up — fabric login begins
    HBA->>Switch: FLOGI (Fabric Login)\nWWPN, WWNN, FC4 capabilities
    Switch-->>HBA: ACC (Accept)\nassign F_Port address (N_Port_ID)
    Switch->>NS: Register WWPN in name server
    NS-->>Switch: Registered

    Note over HBA,NS: Host discovers targets via name server
    HBA->>NS: GID_FT (Get IDs by FC4 Type)\nquery for FCP targets
    NS-->>HBA: List of target N_Port_IDs in zone

    Note over HBA,Storage: Host logs into each target
    HBA->>Storage: PLOGI (Port Login)\nestablish N_Port session
    Storage-->>HBA: ACC (Accept)
    HBA->>Storage: PRLI (Process Login)\nnegotiate FCP parameters
    Storage-->>HBA: ACC — FCP ready
    Note over HBA,Storage: LUN discovery and I/O can begin
```

---

## Dell PowerMax Integration

PowerMax FA (Front-End Adapter) ports are registered as aliases in each Brocade fabric.

```bash
# Create aliases for PowerMax FA ports (get WWPNs from Unisphere)
alicreate "powermax01_fa0e", "5x:xx:xx:xx:xx:xx:xx:xx"
alicreate "powermax01_fa0f", "5x:xx:xx:xx:xx:xx:xx:xx"

# For SRDF replication: Director ports are zoned in the replication zone/fabric
# Ensure SRDF director ports use VSAN/zone separation from production host zones
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Alias name already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

---

## NetApp ONTAP Integration

ONTAP SAN LIFs (Logical Interfaces) have associated WWPNs that log into the Brocade fabric.

```bash
# Get ONTAP target WWPN from ONTAP CLI
# network interface show -fields wwpn

# Create alias for ONTAP SAN LIF
alicreate "netapp01_lif0a", "2x:xx:xx:xx:xx:xx:xx:xx"

# Zone host HBA to ONTAP LIF
zonecreate "esxi-host01_hba0-netapp01_lif0a", "esxi-host01_hba0;netapp01_lif0a"
cfgadd "prod-cfg", "esxi-host01_hba0-netapp01_lif0a"
cfgenable "prod-cfg"
```

---

## Pure Storage FlashArray Integration

Pure target port WWPNs are registered as aliases and zoned per host initiator.

```bash
# Get Pure target port WWPNs from Pure UI: Settings → SAN
alicreate "pure-fa01_ct0.eth4", "52:4a:xx:xx:xx:xx:xx:xx"
alicreate "pure-fa01_ct1.eth4", "52:4a:xx:xx:xx:xx:xx:xx"

# Zone: each host HBA to one Pure target port per controller
zonecreate "esxi-host01_hba0-pure-fa01_ct0", "esxi-host01_hba0;pure-fa01_ct0.eth4"
zonecreate "esxi-host01_hba1-pure-fa01_ct1", "esxi-host01_hba1;pure-fa01_ct1.eth4"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Alias name already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

---

## SNMP and Syslog

```bash
# Check the SNMPv3 users and receivers. Use SHA512 and AES256 where you can
snmpconfig --show snmpv3

# Add a syslog server. -secure needs a certificate on the switch first
syslogadmin --set -ip <siem-ip> -secure
# Verify
syslogadmin --show -ip
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Syslog server already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

**Test SNMP from monitoring server:**

```bash
# Keep the passwords in ~/.snmp/snmp.conf (defAuthPassphrase and defPrivPassphrase), readable only by you.
# Other people on the server can see passwords that you type in a command
snmpget -v3 -u <username> -l authPriv -a SHA-512 -x AES-256 <switch-ip> 1.3.6.1.2.1.1.1.0
```

---

## See also

- [Fabric Os — How It Works](how-it-works.md)
- [Fabric Os — Design Standards](design-standards.md)
