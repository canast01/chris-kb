---
tags:
  - architecture
  - san
description: "How Cisco MDS switches connect hosts to storage: two fabrics, VSANs, logins, zones, domain IDs, links between switches and congestion."
---
# Cisco MDS — How It Works

<div class="kb-summary">
How a Cisco MDS switch connects servers to their storage.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
h: "Host\ntwo ports"
a: "Fabric A\nVSAN 10"
b: "Fabric B\nVSAN 20"
s: "Storage\ntwo controllers"
h <-> a
h <-> b
a <-> s
b <-> s
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## Two Fabrics

A **fabric** is a group of connected storage switches. You need two that share **nothing**: no cable, no switch and no power supply between them. Each host and each array connects to both.

If fabric A stops, the host uses fabric B. So you always change **one fabric at a time**.

## From Cable to Disk

| Step | What happens | See it with |
|---|---|---|
| 1. Link | The port comes up | `show interface brief` |
| 2. Login (FLOGI) | The device tells the switch its WWPN, and gets an address (FCID) | `show flogi database` |
| 3. Name server (FCNS) | The switches share the list of devices | `show fcns database` |
| 4. Zoning | The switch decides who may talk to whom | `show zoneset active` |
| 5. The array | The array decides which disks the host gets | On the array |

A **WWPN** is the fixed name of one port, such as `21:00:00:e0:8b:05:05:04`. If a host can't see its storage, check the steps in this order.

## VSANs

A **VSAN** splits a switch into separate virtual fabrics. Each one has its own logins, zones and addresses.

- A normal port is in **one** VSAN. The link between switches can carry many
- All ports start in **VSAN 1**. Cisco advises you not to use it for production
- You can use the numbers **2 to 4093**, and up to 256 VSANs on a switch
- **VSAN 4094** is a dead end. Ports go there when you delete their VSAN, and they stop working

More: [VSANs](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_vsans.html).

## Zones

A **zone** is a list of devices that may talk to each other. A **zoneset** is a list of zones. Only one zoneset is active in a VSAN.

| | Basic mode (default) | Enhanced mode |
|---|---|---|
| Who can change zones | Several people at once, on different switches | One at a time. The fabric is locked |
| When a change works | At activation | After `zone commit` |
| Default-zone policy | Set on **each** switch. It must be the same on all | Cisco says the fabric enforces and shares it |

- **Full zoneset:** what you're editing. **Active zoneset:** what the switch uses now
- **Default zone:** devices that are in no zone. The normal setting is **deny**
- **Smart zoning:** you mark each member as host (`init`) or storage (`target`). Hosts in the same zone then can't reach each other

More: [Zoning](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_zones.html).

## Device Aliases

A **device alias** is a readable name for a WWPN. The switches share the list.

From 8.5(1), the default is **enhanced** mode: zones store the name. If you change the WWPN behind an alias, the zones follow. In **basic** mode, zones store the WWPN itself, so they don't follow. More: [Device aliases](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/distributing_device_alias_services.html).

## Several Switches in One Fabric

- **ISL:** a link between two switches. A **port channel** joins up to 16 of them
- **Trunking:** one link carries several VSANs
- **Domain ID:** the number of a switch in a VSAN. Two switches with the same number can't join
- **FSPF:** finds the shortest path. It's on by default, and you rarely change it

By default, traffic is spread by source, destination **and** exchange.

## Congestion

Fibre Channel doesn't throw data away when a device is slow. The sender **waits**. One slow host can therefore slow down others that use the same link.

- `show interface fc1/4 counters` shows the waiting time (**TxWait**)
- The **port monitor** warns you. Its default policy only sends alerts
- **DIRL** (from 8.5(1)) slows down the device that causes the problem

More: [Congestion](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/interfaces/cisco-mds-9000-nx-os-interfaces-configuration-guide-9x/congestion_avoidance_isolation.html).

## See also

- [Design Standards](design-standards.md)
- [Ports](ports.md)
- [Procedures](../operations/procedures.md)
