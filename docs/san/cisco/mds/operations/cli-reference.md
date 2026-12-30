---
tags:
  - san
  - operations
description: "Cisco MDS NX-OS commands by task: ports, logins, zones, VSANs, links, hardware and logs, and the commands that stop traffic."
---
# Cisco MDS — Command Reference

<div class="kb-summary">
The commands that you need most, and the ones that can do damage.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
s: "show\nonly reads"
c: "configure terminal\nchanges things now"
z: "activate and\ncommit"
w: "copy run start\nkeeps it"
s -> c -> z -> w
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-operator` for the `show` commands, and `network-admin` for changes
- **Changes:** the first tables only read. **The last ones change the switch**
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

**A change works at once**, before you save it. There's no "apply" step, except for zones and aliases.

## Find Your Way

| Command | What it does |
|---|---|
| `?` | Lists what you can type here |
| `show ... \| include <text>` | Only lines with this text |
| `show ... > bootflash:<file>` | Saves the output on the switch |
| `end` | Leaves configuration mode |
| `terminal length 0` | No pages, for copying long output |

## The Switch

| Command | What you see |
|---|---|
| `show version` | NX-OS version, BIOS, and time since the last restart |
| `show module` | Modules and their state |
| `show environment` | Power, fans, temperature |
| `show system resources` | CPU and memory |
| `show hardware`, `show inventory` | Models and serial numbers |
| `show system redundancy status` | Both supervisors |
| `show feature` | Which features are on |
| `show license` | Licenses |

## Ports and Devices

| Command | What you see |
|---|---|
| `show interface brief` | All ports in one table |
| `show interface fc1/1` | One port, and why it's down |
| `show interface fc1/1 counters` | Errors, and waiting time (TxWait) |
| `show interface fc1/1 transceiver details` | Light levels of the SFP |
| `show interface description` | Port descriptions |
| `show flogi database` | Devices on **this** switch |
| `show fcns database vsan 10` | Devices in the **whole** VSAN |
| `show port-monitor active` | The policy that watches the ports |

## Zones and Aliases

| Command | What you see |
|---|---|
| `show zoneset active vsan 10` | The zones that work now. `*` means logged in |
| `show zone status vsan 10` | Mode, default zone, lock |
| `show zone pending-diff vsan 10` | Changes that wait for a commit |
| `show zone member pwwn <wwpn> vsan 10` | Which zones a device is in |
| `show zone analysis active vsan 10` | How many members aren't logged in, and more |
| `show device-alias database` | All aliases |
| `show device-alias database pending-diff` | Aliases that wait for a commit |

## VSANs, Domains and Links

| Command | What you see |
|---|---|
| `show vsan`, `show vsan membership` | VSANs, and the ports in them |
| `show fcdomain domain-list vsan 10` | The switches in a VSAN |
| `show topology` | Which switch is on which port |
| `show port-channel summary` | Port channels and their members |
| `show interface trunk vsan 10` | Links that carry this VSAN |
| `show cfs merge status name device-alias` | If the switches share the same aliases |

## Logs

| Command | What you see |
|---|---|
| `show logging last 100` | The newest messages |
| `show logging onboard` | Older events, kept through a restart |
| `show accounting log` | Who ran which command |
| `show running-config diff` | What isn't saved yet |

## Common Changes

```text
configure terminal
interface fc1/5
  switchport description <host>
  no shutdown
end
copy running-config startup-config
```

For zones, VSANs and links, follow [Procedures](procedures.md).

## Commands That Can Do Damage

| Command | What happens |
|---|---|
| `zoneset activate` with the wrong name | Other hosts lose their storage |
| `zoneset import`, `zoneset export` | Replace the zoning of one of the two switches |
| `no zone default-zone permit vsan 10` | Cuts off devices that aren't in a zone |
| `clear zone database vsan 10` | Deletes the saved zones of that VSAN |
| `zone commit ... force` | Takes over another person's session |
| `switchport trunk allowed vsan 20` | Replaces the list. Use `add` |
| `shutdown` on a link | Can split the fabric |
| `fcdomain restart` | Can stop traffic on this switch. With `disruptive`, on the whole VSAN |
| `no vsan 10` | All its ports stop |
| `feature npv` | **Erases the switch** and restarts it |
| `write erase` | Deletes the startup settings |
| `reload`, `install all` | Restart the switch, or start an upgrade |
| `no feature tacacs+` | Deletes all its settings |
| `debug` | Can overload a busy switch. Only if Cisco asks |

## Different from Nexus

Some commands from Nexus or older Cisco devices don't belong on an MDS switch:

- A port channel is `port-channel 1`, not `san-port-channel 1`
- **TE** is what a trunking link becomes. You can't set it as a mode
- Load balancing is set for each **VSAN**, in `vsan database`
- SSH keys come from `ssh key`, not from `crypto key`

Cisco's lists: [Show commands](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/command/cisco-mds-9000-nx-os-command-reference-guide-9x/show_commands.html) and [S commands](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/command/cisco-mds-9000-nx-os-command-reference-guide-9x/s_commands.html).

## See also

- [Procedures](procedures.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Scripts](scripts.md)
