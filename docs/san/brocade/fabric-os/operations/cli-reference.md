---
tags:
  - operations
  - san
description: "Fabric OS commands by topic. First those that only read, then those that change something, with what they interrupt."
---
# Brocade Fabric OS — CLI Reference

<div class="kb-summary">
Commands by topic: first those that only read, then those that change something.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

Type `help <command>` on the switch for all options. Capital letters don't matter. On a director, `<port>` means slot and port, such as `3/12`.

Broadcom's list: [Fabric OS commands](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands.html).

## Only Read

### Switch

| Command | Shows |
|---|---|
| `switchshow` | State, domain ID, zoning and all ports |
| `mapsdb --show` | Overall health, and the reasons |
| `firmwareshow` | Version on both partitions |
| `hashow` | Both control processors of a director |
| `chassisshow`, `slotshow` | Hardware, serial numbers, blades |
| `sensorshow`, `psshow`, `fanshow`, `tempshow` | Power, fans, temperature |
| `license --show` | Licences |
| `ipaddrshow`, `dnsconfig --show`, `tsclockserver` | Address, DNS, time |
| `snmpconfig --show snmpv3`, `syslogadmin --show -ip` | Where alerts go |

### Ports

| Command | Shows |
|---|---|
| `portshow <port>` | State, and what's connected |
| `porterrshow` | Error counters of all ports |
| `portstatsshow <port>` | All counters of one port. `tim_txcrd_z` going up means that it waits for the other side |
| `portperfshow -t 10` | Traffic now, every 10 seconds. Ctrl+C ends it |
| `sfpshow <port>`, `sfpshow -health` | Optic: light, temperature, health |
| `portcfgshow <port>` | Settings |
| `portloginshow <port>` | Which devices are logged in |
| `portbuffershow` | Buffers, for long links |

### Fabric

| Command | Shows |
|---|---|
| `fabricshow` | All switches. `>` marks the principal one |
| `islshow`, `trunkshow` | Links between switches |
| `topologyshow`, `urouteshow` | The way to each switch |
| `pathinfo <domain>` | Every step to another switch. It takes a **domain ID**, and not a WWN |
| `nsshow` | Devices on this switch |
| `nsallshow` | Addresses of all devices in the fabric |
| `nodefind <wwn or alias>` | One device, anywhere |
| `trunkdebug <port1> <port2>` | Why two links don't form a trunk |

### Zoning

| Command | Shows |
|---|---|
| `cfgactvshow` | Zoning **in use now** |
| `cfgshow` | Everything that's defined, and what's in use |
| `cfgshow --transdiffsonly` | Only your open change |
| `cfgtransshow --opentrans` | Who else has an open change |
| `alishow "<name>"`, `zoneshow "<name>"` | One alias or zone. `*` works |
| `nszonemember <wwn>` | What this device can talk to |
| `defzone --show` | What happens when no zoning is active |
| `cfgsize` | Space for zoning |

### Logs and Virtual Fabrics

| Command | Shows |
|---|---|
| `errshow`, `errdump` | Messages, by page or all at once |
| `auditdump --show` | Who changed what |
| `portlogshowport <index>` | Events of one port |
| `fosconfig --show`, `lscfg --show` | Is Virtual Fabrics on, and which logical switches exist |
| `setcontext <fid>` | Go to another logical switch. **128 is the default one**, and not the base switch |

## Change Something

| Command | Careful |
|---|---|
| `alicreate`, `zonecreate`, `zoneadd`, `cfgadd` | Nothing happens before `cfgenable`. See [Procedures](procedures.md#add-a-zone) |
| `cfgsave` | Saves for the whole fabric, but doesn't make it active |
| `cfgenable "<cfg>"` | **Replaces all active zoning**, and saves it |
| `portenable`, `portcfgpersistentenable` | |
| `portdisable`, `portcfgpersistentdisable` | The device loses this path |
| `portdecom <port>` | For links between switches. No data is lost |
| `portcfgspeed`, `portcfgtrunkport` | The port goes off and on |
| `portstatsclear`, `errclear` | **Deletes evidence.** Save it first |
| `configupload` | A [backup](backup-restore.md). Changes nothing on the switch |
| `lscfg --config <fid> -port <port>` | Moves a port to another logical switch. Its device loses the connection |

## Dangerous

| Command | What can happen |
|---|---|
| `cfgdisable`, `cfgclear` | All zoning off, or deleted. **Servers can lose their storage** |
| `defzone --allaccess` | Without active zoning, every device sees every other one |
| `switchdisable`, `chassisdisable` | All ports off |
| `configdownload` | Replaces the settings. The switch must be off |
| `fosconfig --enable vf`, `--disable vf` | The whole chassis restarts |
| `hafailover` | Changes the control processor. Without interruption **only** if `hashow` says `HA State synchronized` |
| `firmwaredownload -s` | Not for a normal [upgrade](install-upgrade.md) |
| `portloopbacktest` | Needs the whole chassis switched off |

## Accounts

Read with `userconfig --show -a` and `roleconfig --show -all`. To change something, see [Access Control](../security/access-control.md): a mistake can lock you out.

## Before you begin

- **Look first.** Use the commands that only read until you know the reason
- Check that you're on the right switch **and** the right logical switch
- Save the output before you change anything

## See also

- [Procedures](procedures.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Scripts](scripts.md)
