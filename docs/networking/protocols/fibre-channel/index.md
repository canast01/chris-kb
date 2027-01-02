---
tags:
  - networking
description: "Fibre Channel explained: how a server reaches its storage through two separate fabrics, the most important terms, and read-only commands for Brocade and Cisco."
---
# Fibre Channel

<div class="kb-summary">
Fibre Channel is a separate network for storage. Servers reach their disks through two independent fabrics, so one failure never cuts them off.

*Applies to: Brocade Fabric OS 9 and later · Cisco MDS NX-OS 9 and later*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="wwns/"><strong>WWNs</strong><span>The addresses of ports, and where to find them.</span></a>
<a class="kb-card" href="zoning/"><strong>Zoning</strong><span>Who may talk to whom, with commands for both vendors.</span></a>
<a class="kb-card" href="fabric-login/"><strong>Fabric Login</strong><span>What happens when a port connects.</span></a>
<a class="kb-card" href="paths/"><strong>Paths</strong><span>Check multipathing on Linux, Windows and ESXi.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Link, login, zone, storage, server: in this order.</span></a>
</div>

## In one picture

```d2
direction: down

h: "Server" {
  a: "HBA port 1"
  b: "HBA port 2"
}
fa: "Fabric A\nown switches, own zones"
fb: "Fabric B\nown switches, own zones"
s: "Storage" {
  c1: "Controller 1"
  c2: "Controller 2"
}

h.a -> fa
h.b -> fb
fa -> s.c1
fa -> s.c2
fb -> s.c1
fb -> s.c2
```


## Terms

| Term | Meaning |
|---|---|
| HBA | The Fibre Channel card in the server |
| WWPN | The fixed address of one port. Zones use it |
| FCID | The short address that the switch gives a port when it logs in |
| Name server | The list of all ports in the fabric |
| Zone | Ports that may talk to each other |
| ISL | Link between two switches |
| VSAN | A separate fabric inside a Cisco switch. Brocade has virtual fabrics |
| BB credits | How many frames a port may send before the other side confirms |

## Rules

1. **Two fabrics that are never connected.** A mistake in one then can't reach the other.
2. Change one fabric, check **all paths**, and only then change the other one.
3. The slowest part decides the speed. A port usually works with the two older speeds as well, for example 64, 32 and 16 Gbit/s. Check the vendor's support list.

## Read-only health check

```text
# Brocade
switchshow          ports and their state
fabricshow          switches in the fabric
nsshow              ports that are logged in to this switch
porterrshow         error counters
cfgactvshow         active zones
mapsdb --show       health summary

! Cisco MDS
show interface brief
show flogi database
show fcns database
show interface counters brief
show zoneset active
```

## Sources

- Broadcom: [Fabric OS documentation](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os.html)
- Cisco: [MDS 9000 fabric configuration guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_zones.html)
