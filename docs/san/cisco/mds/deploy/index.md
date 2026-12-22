---
tags:
  - deployment
  - san
search:
  boost: 1.5
---

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
rack_and_cable: "Rack and Cable" {shape: rectangle}
initial_nxos_setup: "Initial NX-OS Setup" {shape: rectangle}
configure_vsan_and_port_channels: "Configure VSAN and Port Channels" {shape: rectangle}
zone_configuration: "Zone Configuration" {shape: rectangle}
ndfc_integration: "NDFC Integration" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> rack_and_cable
rack_and_cable -> initial_nxos_setup
initial_nxos_setup -> configure_vsan_and_port_channels
configure_vsan_and_port_channels -> zone_configuration
zone_configuration -> ndfc_integration
ndfc_integration -> validate
```

## Before you begin

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

# Cisco MDS — Initial Deployment

This guide covers deploying a Cisco MDS 9000 series SAN switch from physical installation through validated host connectivity. Applies to Cisco MDS 9132T, 9148T, 9396T fixed-port switches and MDS 9706/9710/9718 directors running NX-OS 8.x or 9.x.

---

## Prerequisites

**Hardware:**

- Cisco MDS 9000 series switch or director chassis with line card modules installed
- 16Gb, 32Gb, or 64Gb FC SFP transceivers (Cisco requires Cisco-branded optics unless `service unsupported-transceiver` is enabled)
- FC cables matching transceiver type (OM3/OM4 multi-mode for short runs)
- OOB management switch for MGMT0 Ethernet port

**Fabric design decisions (make before installing):**

- VSAN IDs: unique per logical fabric — typically VSAN 10 for Fabric A, VSAN 20 for Fabric B
- Domain ID: unique per switch within a VSAN — reserve one domain ID per switch
- Port channel grouping for ISLs if multiple links connect two switches
- Zone naming convention (e.g., `z_<hostname>_<hba_port>_<storage_wwn_short>`)

**Credentials and access:**

- Console cable (USB mini or RJ-45 depending on model) for initial setup
- NX-OS license: MDS switches require a SAN\_ENTERPRISE\_PKG license for advanced features (IVR, SME encryption). Base features (VSANs, zones) are included in the base license.
- Cisco NDFC (formerly DCNM) or Cisco Fabric Manager details if adding to centralized management

---

## Rack and Cable

1. Mount the switch in the rack using the provided rack ears. Directors go into a Cisco-supplied cabinet or a standard 42U rack with reinforced rails.
2. For director chassis: install Supervisor modules first (slots 1 and 2), then line cards. Do not mix 16G and 32G line cards in the same VSAN without verifying compatibility.
3. Connect redundant PDU cables from each power supply to separate circuit feeds.
4. Connect the MGMT0 port to the OOB management switch.
5. Install SFPs in ISL ports and connect ISL cables between switches.
6. Install SFPs in host-facing and storage-facing ports and connect cables.
7. Power on the switch. First boot takes 5–10 minutes. The supervisor STATUS LED turns solid green when NX-OS is ready.

---

## Initial NX-OS Setup

Connect via serial console (9600 baud, 8N1) for initial setup.

Walk through the setup dialog:

```text
Enter the switch name: mds-fab-a-01
Continue with Out-of-band (mgmt0) management configuration? (yes/no) [y]: y
Mgmt0 IPv4 address: 10.0.0.20
Mgmt0 IPv4 netmask: 255.255.255.0
IPv4 address of default gateway: 10.0.0.1
Configure advanced IP options? (yes/no) [n]: n
Enable the ssh service? (yes/no) [n]: y
Configure the ntp server? (yes/no) [n]: y
NTP server IPv4 address: 10.0.0.5
Configure CFS distribution? (yes/no) [y]: y
# Accept remaining defaults
```

Verify basic connectivity:

```bash
ping 10.0.0.1 vrf management
```

**Apply NX-OS license:**

```bash
copy tftp://10.0.0.100/mds-license.lic bootflash:
license install bootflash:mds-license.lic
show license
```

---

## Configure VSAN and Port Channels

**Create VSANs:**

VSANs logically segment the fabric. Create a VSAN for each fabric (A and B).

```bash
vsan database
  vsan 10 name "Fabric-A"
  vsan 20 name "Fabric-B"

# Verify:
show vsan
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% VSAN 10 already exists` | Don't delete it: it may carry live traffic. Check `show vsan 10` and `show vsan 10 membership`, then use another ID if it's in use. |

**Assign ports to VSANs:**

```bash
vsan database
  vsan 10 interface fc1/1-16    # Host-facing ports for Fabric A
  vsan 20 interface fc1/17-32   # (Not used on a single-fabric switch — adjust for your topology)
```

**Set the domain ID per VSAN:**

```bash
# New, isolated switch only. Check that each ID is unused. A change after the switch is
# live needs a restart that stops traffic across the VSAN.
fcdomain domain 1 preferred vsan 10
fcdomain domain 2 preferred vsan 20
```

**Configure ISL Port Channels (if multiple ISL links exist):**

```bash
interface port-channel 1
  channel mode active
  switchport mode E
  switchport trunk allowed vsan 10

interface fc1/33
  channel-group 1 force
interface fc1/34
  channel-group 1 force

# Verify trunk:
show interface port-channel 1
show topology vsan 10
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Port fc1/33 is already bound to a channel group` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

---

## Zone Configuration

Cisco MDS uses Enhanced Zoning or Smart Zoning. Enhanced Zoning (default from NX-OS 8.x) allows per-VSAN zone databases and is recommended.

**Create zones using WWN-based membership:**

```bash
zone name z_esx01_hba0_pmax_fa1_p0 vsan 10
  member pwwn 10:00:00:90:fa:11:22:33   ! Host HBA WWN
  member pwwn 50:00:09:73:00:1a:2b:3c   ! Storage target WWN

zone name z_esx01_hba1_pmax_fa2_p0 vsan 10
  member pwwn 10:00:00:90:fa:11:22:34
  member pwwn 50:00:09:73:00:1a:2b:3d
```

**Create a zoneset and add zones:**

```bash
zoneset name zs_fabric_a vsan 10
  member z_esx01_hba0_pmax_fa1_p0
  member z_esx01_hba1_pmax_fa2_p0
```

**Activate the zoneset:**

```bash
zoneset activate name zs_fabric_a vsan 10

# Save the zone configuration:
copy running-config startup-config
```

**Verify zones:**

```bash
show zoneset active vsan 10
show zone member vsan 10
show fcns database vsan 10
# Host and storage WWNs should appear in the name server database
```

---

## NDFC Integration

Cisco Nexus Dashboard Fabric Controller (NDFC) provides centralized management for Cisco SAN fabrics.

**Enable SNMP on the MDS switch for NDFC discovery:**

```bash
snmp-server community public ro
snmp-server host 10.0.0.30 traps version 2c public
snmp-server enable traps all
```

**Enable CFS (Cisco Fabric Services) for zone distribution:**

CFS automatically distributes zone changes across all switches in the VSAN when activated.

```bash
cfs enable
cfs distribute
show cfs status
```

**Add the MDS switch to NDFC:**

1. Log in to the NDFC web interface at `https://<ndfc_server>`.
2. Navigate to **SAN > Fabrics > Add Fabric**.
3. Enter the MDS switch management IP, credentials, and SNMP community.
4. NDFC discovers the switch and the VSAN topology.
5. Verify the switch appears in **SAN > Switches** with all VSANs correctly identified.

For initial NDFC deployment, see the Cisco DCNM deployment guide.

---

## Host Connectivity

After zoning is configured, verify hosts can see storage.

**Check name server entries:**

```bash
show fcns database detail vsan 10
# Verify host HBA WWNs and storage target WWNs both appear
# FC4 type should show SCSI FCP for storage targets
```

**Verify zone enforcement:**

```bash
show zone member pwwn 10:00:00:90:fa:11:22:33 vsan 10
# Should list the zones containing this HBA WWN
```

**From the host (Linux):**

```bash
rescan-scsi-bus.sh
lsscsi
multipath -ll
# Storage paths should be visible through the MDS switch
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rescan-scsi-bus.sh: command not found` | Install sg3_utils (`yum install sg3_utils` or `apt-get install sg3-utils`), which provides `rescan-scsi-bus.sh`. |

---

## Validate

**Fabric health check:**

```bash
show interface fc1/1-16 brief
# All connected ports should show State: up, Speed: 16G (or 32G)
# No ports should show State: down unexpectedly

show fcdomain vsan 10
# Principal switch and domain assignments should be consistent

show topology vsan 10
# ISL topology should match the cabling plan
```

**Error counter check:**

```bash
show interface fc1/1 counters
# Check: signal_loss, sync_loss, link_failure, invalid_crc
# All should be zero on a clean deployment

# Clear counters after initial verification:
clear counters interface fc1/1
```

**End-to-end path verification:**

```bash
# Test FC ping from switch to a storage target port:
fcping pwwn 50:00:09:73:00:1a:2b:3c vsan 10 count 5
# Should show 5/5 successful responses
```

**Traceroute within the fabric:**

```bash
fctrace pwwn 50:00:09:73:00:1a:2b:3c vsan 10
# Shows each hop through the fabric to the target port
```

Save configuration:

```bash
copy running-config startup-config
```

---

## Verify

- **Cluster health:** all nodes show online in the management UI
- **Volume access:** mount a test LUN/NFS export from a host and confirm read/write
- **Replication:** confirm replication partner shows last-sync within RPO window

---

## See also

- [Mds — Procedures](../operations/procedures/)
- [Mds — Common Issues](../troubleshooting/common-issues/)
- [Mds — How It Works](../architecture/how-it-works/)
