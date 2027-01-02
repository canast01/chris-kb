---
tags:
  - architecture
  - san
description: "How a Brocade fabric works, in simple words: how a server signs in and finds its storage, zones, trunks between switches, virtual fabrics, MAPS and long distance."
---
# Brocade Fabric OS — How It Works

<div class="kb-summary">
What happens between plugging in a cable and seeing a disk, and the parts that make up a fabric.

*Applies to: Brocade FOS 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "Server\nwith two ports"
a: "Fabric A"
b: "Fabric B"
s: "Storage\nwith ports in both"
h -> a
h -> b
a -> s
b -> s
```
## The Main Idea

You build **two separate fabrics**, A and B. They are never connected to each other. If one fails, or somebody makes a mistake in it, the other still works.

A **fabric** is one or more switches that work as one. One of them, the **principal switch**, gives each switch its number (the *domain ID*). Each number may exist only once.

## From the Cable to the Disk

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Server signs in\nand gets an address"
b: "2. Server registers\nwith the name server"
c: "3. Server asks:\nwhich storage is there?"
e: "4. Switch answers only\nwith its own zone"
f: "5. Server signs in\nto the storage port"
g: "6. Disks appear"
a -> b -> c -> e -> f -> g
```
| Step | Name | What can go wrong |
|---|---|---|
| 1 | FLOGI | cable, SFP, speed, port switched off |
| 2, 3, 4 | name server | **zone** is missing or not active |
| 5 | PLOGI, PRLI | zone, or the storage port |
| 6 | SCSI or NVMe | the storage doesn't know this server (LUN masking) |

So a server that is signed in but sees no disk: look at the zone first, and then at the storage.

Each port has a fixed name (**WWPN**), and gets an address when it signs in. If something changes, the switch tells the others in the same zone. That message is called *RSCN*.

```text
switchshow                  ports, and who is connected
portloginshow <port>        who signed in on this port
nsshow                      devices on this switch
nsallshow                   addresses in the whole fabric
nodefind <wwpn>             where is this device?
```

## Zones

A zone says who may talk to whom. Without a common zone, two devices **don't see** each other.

| Kind | Members | Use it |
|---|---|---|
| By name | WWPN | **Normal.** The cable can move to another port |
| By port | switch number, port number | special cases |
| Peer zone | one side sees all, the others don't see each other | many servers with one array |

- **One server port per zone**, with the storage ports that it needs. Or use a peer zone
- Don't mix names and ports. On Gen 6 switches, the hardware then only checks the sign-in, and no longer each frame ([Broadcom](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-administration/9-2-x/Administering-Advanced-Zoning-AG/v26773425.html))
- "By name" is **not** less safe. The hardware checks both kinds

A change only counts when it's **active** (`cfgenable`). That replaces the active rules in the whole fabric. So look at the difference first: [Procedures](../operations/procedures.md).

## Trunks Between Switches

Several cables between two switches can work as **one** thick line. The traffic spreads over all of them, and if one cable fails, the rest go on.

Needed: a license on many models, the same speed, and ports of the same port group. Trunking is switched on for each port with `portcfgtrunkport`. When you change it, the port can go down for a moment.

```text
islshow          lines between switches
trunkshow        which cables form a trunk
portperfshow     traffic on each port
```

`porttrunkarea` is something else: it's for trunks to a device, such as an Access Gateway, and not between normal switches.

## Virtual Fabrics

One big switch can be split into several logical ones. Each has its own number (**FID**), its own zones and its own ports. A port belongs to only one of them.

```text
lscfg --show          logical switches and their ports
setcontext <fid>      work in another one
```

Look at **which one you are in** before you change something. Moving a port to another logical switch interrupts it.

## MAPS: The Switch Watches Itself

MAPS compares counters with limits, and sends an alarm: bad cables, full lines, hot parts, or a device that takes its data too slowly.

```text
mapsdb --show                 health, and which rules reacted
mapspolicy --show -summary    which policy is active
```

A device that is too slow can hold up **others** on the same line. So don't ignore these alarms.

## Long Distance over IP

Extension switches, such as the 7810 and 7850, send Fibre Channel through an IP network to another site. This is often used for replication such as SRDF.

- A **tunnel** contains one or more **circuits**. Use two circuits over two lines
- Ask the maker of the **storage** how much delay is allowed. It depends on the kind of replication, not only on the switch

```text
portshow fciptunnel -c        tunnels and their circuits
portshow fcipcircuit          circuits only
```

## Sources

- Broadcom: [Zoning enforcement](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-administration/9-2-x/Administering-Advanced-Zoning-AG/v26773425.html), [Peer zoning](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-administration/9-2-x/Administering-Advanced-Zoning-AG/v26773885.html), [portShow](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portShow_922.html), [trunkShow](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/trunkShow.html)

## See also

- [Design Standards](design-standards.md)
- [Integrations](integrations.md)
- [Install](../deploy/index.md)
