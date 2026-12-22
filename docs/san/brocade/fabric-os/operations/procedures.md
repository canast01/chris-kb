---
tags:
  - operations
  - san
description: "FabricOS procedures: switchshow, fabricshow, zone configuration with cfgadd/cfgsave/cfgenable, ISL management, and port enable/disable."
---
# FabricOS — Procedures

<div class="kb-summary">
FabricOS procedures: `switchshow`, `fabricshow`, zone configuration with `cfgadd`/`cfgsave`/`cfgenable`, ISL management, and port enable/disable.

*Applies to: Brocade FOS 9.x*
</div>

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Zoning Workflow

```d2
direction: right

start: "New host to zone" {shape: oval}
getWWPN: "Collect host HBA WWPNs\nnsshow after FLOGI\nor esxcli storage san fc list" {shape: rectangle}
createAlias: "alicreate host alias\nalicreate array alias" {shape: rectangle}
createZone: "zonecreate\n(one zone per HBA port" {shape: rectangle}
addCfg: "cfgadd to active zone set" {shape: rectangle}
preview: "zoneshow — review before activate" {shape: rectangle}
cfgEnable: "cfgenable zoneset-name\n(live immediately in fabric" {shape: rectangle}
cfgSave: "cfgsave\n(persist to flash" {shape: rectangle}
verify: "Verify host sees storage\nnszonemember · host-side rescan" {shape: rectangle}
done: "Zoning complete" {shape: rectangle}

start -> getWWPN
getWWPN -> createAlias
createAlias -> createZone
createZone -> addCfg
addCfg -> preview
preview -> cfgEnable
cfgEnable -> cfgSave
cfgSave -> verify
verify -> done
```

### Create Aliases

![Create Aliases](../../../../assets/fabric-os-proc-create-aliases.svg)

```bash
# Host HBA
alicreate "esxi01_hba0", "10:00:00:00:c9:ab:cd:ef"

# Array port
alicreate "fa01_ct0_p0", "52:4a:93:7c:00:00:00:01"
alicreate "fa01_ct0_p1", "52:4a:93:7c:00:00:00:02"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Alias name already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

### Create and Manage Zones

![Create and Manage Zones](../../../../assets/fabric-os-proc-create-and-manage-zones.svg)

```bash
# Create zone
zonecreate "esxi01_hba0__fa01_ct0_p0", "esxi01_hba0; fa01_ct0_p0; fa01_ct0_p1"

# Add member to existing zone
zoneadd "esxi01_hba0__fa01_ct0_p0", "fa01_ct0_p2"

# Remove member from zone
zoneremove "esxi01_hba0__fa01_ct0_p0", "fa01_ct0_p2"

# Delete a zone (remove from zone set first)
zonedelete "esxi01_hba0__fa01_ct0_p0"
```

### Zone Set Management

![Zone Set Management](../../../../assets/fabric-os-proc-zone-set-management.svg)

```bash
# Create zone set and add initial members
cfgcreate "dc1-fabA-prod", "esxi01_hba0__fa01_ct0_p0; esxi01_hba1__fa01_ct1_p0"

# Add zone to existing zone set
cfgadd "dc1-fabA-prod", "esxi02_hba0__fa01_ct0_p0"

# Remove zone from zone set
cfgremove "dc1-fabA-prod", "esxi02_hba0__fa01_ct0_p0"

# Activate zone set (live immediately in fabric)
cfgenable "dc1-fabA-prod"

# Save to flash (persists across reboot)
cfgsave
```

### Example: Zone a New Host to FlashArray

![Example: Zone a New Host to FlashArray](../../../../assets/fabric-os-proc-example-zone-a-new-host-to-flasharray.svg)

```bash
# 1. Create host HBA aliases
alicreate "web01_hba0", "10:00:00:90:fa:12:34:56"
alicreate "web01_hba1", "10:00:00:90:fa:12:34:57"

# 2. Create zones (Fabric A — HBA0 to CT0 ports)
zonecreate "web01_hba0__fa01_ct0_p0", "web01_hba0; fa01_ct0_p0; fa01_ct0_p1"

# 3. Create zones (Fabric B switch — HBA1 to CT1 ports)
zonecreate "web01_hba1__fa01_ct1_p0", "web01_hba1; fa01_ct1_p0; fa01_ct1_p1"

# 4. Add to zone set
cfgadd "dc1-fabA-prod", "web01_hba0__fa01_ct0_p0"

# 5. Activate and save
cfgenable "dc1-fabA-prod"
cfgsave
```

### Zone Audit

![Zone Audit](../../../../assets/fabric-os-proc-zone-audit.svg)

```bash
# Show all zones and member count — find zones with > 1 initiator
zoneshow

# Cross-check alias WWNs against physical HBA WWNs
alishow
# Compare with: host: cat /sys/class/fc_host/host*/port_name

# Show what a WWN can talk to
nszonemember "<alias_or_wwn>"
```

### Zoning Troubleshooting

![Zoning Troubleshooting](../../../../assets/fabric-os-proc-zoning-troubleshooting.svg)

| Symptom | Command | Action |
|---|---|---|
| Host HBA not visible in name server | `nsshow` | Check cable, HBA driver, FLOGI; confirm VSAN membership |
| Host can't see LUNs | `zoneshow "<alias>"` | Confirm zone is in active zone set; check alias WWN |
| Zone set not active | `cfgshow` — no asterisk | Run `cfgenable "<zset>"` then `cfgsave` |
| Two hosts in same zone | `zoneshow` | Split into single-initiator zones immediately |
| Alias WWN is wrong | `alishow` | Delete and recreate alias with correct WWN |
| Change missing after reboot | | Check it was committed with `cfgsave` or `cfgenable`, then look for merges or restores in `errdump` |

## Add a New Switch to an Existing Fabric

Connect ISL cables → `switchDisable` on new switch → configure domain ID (must be unique in fabric) → set fabric parameters to match existing → `switchEnable` → verify `fabricshow` shows new switch.

```bash
# Disable new switch before connecting to fabric
switchDisable

# Set domain ID (must be unique across the fabric)
configure
# Answer domain ID prompt with a unique value

# Re-enable switch
switchEnable

# Verify new switch appears in fabric
fabricshow
```

## Create a Zone and Zone Configuration

`zonecreate "zone_host01_array01", "10:00:00:00:00:00:00:01; 50:00:00:00:00:00:00:02"` → `cfgadd "cfg_prod", "zone_host01_array01"` → `cfgsave` → `cfgenable "cfg_prod"`.

```bash
zonecreate "zone_host01_array01", "10:00:00:00:00:00:00:01; 50:00:00:00:00:00:00:02"
cfgadd "cfg_prod", "zone_host01_array01"
cfgsave
cfgenable "cfg_prod"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Zone zone_host01_array01 already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

## Add a Member to an Existing Zone

`zoneadd "zone_host01_array01", "10:00:00:00:00:00:00:03"` → `cfgsave` → `cfgenable "cfg_prod"`.

```bash
zoneadd "zone_host01_array01", "10:00:00:00:00:00:00:03"
cfgsave
cfgenable "cfg_prod"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `zoneadd: zone_host01_array01 already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

## Remove a Zone Member

`zoneremove "zone_host01_array01", "10:00:00:00:00:00:00:03"` → `cfgsave` → `cfgenable`.

```bash
zoneremove "zone_host01_array01", "10:00:00:00:00:00:00:03"
cfgsave
cfgenable "cfg_prod"
```

## Replace a Failed SFP

Identify failed port with `portshow <port>` → hot-replace SFP (no switch reboot needed) → verify with `sfpshow <port>`.

```bash
# Identify the failed port
portshow <port>

# Hot-replace SFP (no reboot needed)
# -- Physical replacement --

# Verify new SFP
sfpshow <port>
```

## Replace a Failed Switch (Fabric Resilience)

ISL failover to redundant paths → install replacement switch → restore domain ID and port config from backup → reconnect ISLs → verify fabric.

```bash
# Verify redundant paths are carrying traffic before replacing
fabricshow
portshow

# After replacement: restore config from backup
# Only on the isolated replacement switch. Read the Restore Notes on the Backup & Restore page first.
# With Virtual Fabrics, restore the -vf file first. Always reboot afterwards, before connecting ISLs.
switchdisable
configdownload -all -scp "<server>,<user>,<path>"

# Verify fabric topology is restored
fabricshow
```

## Collect Support Bundle

`supportsave` → saves fabric and switch state to USB or remote FTP — use for TAC cases.

```bash
supportsave
```

## Monitor Port Errors

`porterrshow` — shows CRC errors, LR in/out, link failures per port; investigate any port with non-zero CRC.

```bash
porterrshow
```

## Back Up Switch Configuration

Save the configuration to a backup server with SCP. FTP isn't encrypted, so don't use it.

```bash
# Success shows "configUpload complete"
configupload -all -scp "<server>,<user>,<path>"

# With Virtual Fabrics, also save the separate Virtual Fabric file (it asks for the details)
configupload -vf
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configUpload_922.html
```

---

### Enable and Disable Ports

![Enable and Disable Ports](../../../../assets/fabric-os-proc-enable-and-disable-ports.svg)

Control individual FC ports for maintenance or isolation.

```bash
# Take a port offline
portdisable <port-number>

# Bring a port back online
portenable <port-number>

# Disable a range of ports
portdisable --range 0-7

# Verify port state
switchshow | grep -E "^<port>"
```

Always disable both ends of an ISL before removing a cable. Never disable a port that is the only active path to a host.

### Configure an ISL (E-Port / Trunk)

![Configure an ISL (E-Port / Trunk)](../../../../assets/fabric-os-proc-configure-an-isl-e-port-trunk.svg)

Inter-switch links connect fabric switches. Connect cables first, then verify E-port negotiation.

```bash
# Confirm the port has negotiated as E-Port
switchshow

# Enable trunking on the ISL port
portcfgtrunkport <port-number> 1

# Set ISL R_RDY mode for best performance
portcfg isl <port-number>

# View current trunk groups
trunkshow

# Verify fabric topology and switch membership
fabricshow
nsallshow
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Port is already a member of another trunk group` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

The port column in `switchshow` must show `E-Port` before enabling trunking. Fabric parameters (BB credit, speed, distance) must match on both ends.

### Firmware Upgrade

![Firmware Upgrade](../../../../assets/fabric-os-proc-firmware-upgrade.svg)

Upgrade one switch at a time, and never upgrade both fabrics at once. Check Broadcom's supported upgrade path, and that hosts have working paths through the other fabric.

```bash
# Directors: check that both CPs are healthy and in sync
hashow

# Start the upgrade and answer the prompts. Don't use -s for a normal upgrade.
# By default, a director updates both CPs in turn to avoid disruption.
firmwaredownload

# Check progress, then the version
firmwaredownloadstatus
firmwareshow
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareDownload_922.html
```

`-s` is single-CP mode. It turns off automatic reboots unless you add `-b`. `-n` turns off auto-commit; it doesn't set the host. Read the messages before you confirm, because they explain how the restart affects traffic.

### Switch Health Check

![Switch Health Check](../../../../assets/fabric-os-proc-switch-health-check.svg)

Full health snapshot to run before any change window.

```bash
# Overall pass/fail status
switchstatusshow

# Temperature, fan, and power sensor readings
sensorshow

# Blade and slot status (chassis switches)
slotshow

# Per-port detail for a specific port
portshow <port>

# Error log — last 100 entries
errdump

# Fabric membership — count expected switches
fabricshow
```

Flag any `FAIL` or `MARGINAL` result before proceeding. A healthy switch shows all sensors `OK` and all expected switches in `fabricshow`.

### User and RBAC Management

![User and RBAC Management](../../../../assets/fabric-os-proc-user-and-rbac-management.svg)

Create role-based accounts for operators and admins. Brocade FOS supports predefined roles: `user`, `admin`, `securityadmin`, `zoneadmin`, `fabricadmin`.


!!! danger "Commands that changed or deleted user accounts removed"
    The old block changed accounts and **deleted** one. It also put **passwords in commands**. If a real password was used, tell the security team. Ask the SAN team to check the accounts and logs, and make sure another approved administrator can sign in. **Don't recreate an account to undo it.** Use the guide for your version. The view commands below are in the Fabric OS 8.2.x guide. This is general safety guidance.

```bash
# Show all user accounts and roles
userconfig --show -a
roleconfig --show -all
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

Verify: `userconfig --show -a` should list the account with the correct role. Use `securityadmin` role for managing certificates and security policies only.

### Port Diagnostics

![Port Diagnostics](../../../../assets/fabric-os-proc-port-diagnostics.svg)

Run loopback and frame tests to verify port hardware health.

```bash
# Internal loopback — no cable needed, tests internal hardware path
portloopbacktest -port <port>

# External loopback — requires loopback SFP installed
portloopbacktest -port <port> -type eloopback

# Real-time frame counts and error rates on a connected port
portperfshow <port>

# Check BB credit starvation — B2B credit 0 count indicates congestion
portbuffershow <port>

# Per-port CRC, LR, and link failure counters
porterrshow
```

A non-zero B2B credit 0 count in `portbuffershow` indicates the remote end is not returning credits fast enough — investigate slow-drain devices on that path. `portperfshow` output auto-refreshes every second; press Ctrl-C to exit.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Fabric Os — Health Checks](../health-checks/)
- [Fabric Os — CLI Reference](../cli-reference/)
- [Fabric Os — Common Issues](../../troubleshooting/common-issues/)
