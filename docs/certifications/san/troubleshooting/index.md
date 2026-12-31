---
tags:
  - certification
  - san
description: "A fixed order to find SAN faults: link, login, name server, zoning, LUN masking, and links between switches."
---
# SAN Troubleshooting

<div class="kb-summary">
Go from the cable upwards, and you'll find most SAN faults quickly.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
l: "1. Is the link up?"
f: "2. Did the port log in?"
n: "3. Is it in the\nname server?"
z: "4. Are both ports in\nthe ACTIVE zoning?"
m: "5. Does the array give\nthe LUN to this server?"
h: "6. Rescan the server"
l -> f -> n -> z -> m -> h
```

## Before you begin

- **Only look first.** All commands on this page only show something
- Is it one server, one switch or everything? **Everything at once** is rarely a cable
- What changed last? Ask before you search
- Does the second fabric still work? Then you have time. **Don't touch the good side**

## A server doesn't see its disk

| Step | Brocade | Cisco MDS | Bad if |
|---|---|---|---|
| 1. Link | `switchshow` | `show interface brief` | The port isn't online |
| 2. Login | `switchshow` shows the WWPN | `show flogi database` | The WWPN is missing |
| 3. Name server | `nsshow` | `show fcns database vsan 10` | Server or storage is missing |
| 4. Zoning | `cfgactvshow` | `show zoneset active vsan 10` | One of the two isn't in the zone |
| 5. LUN | On the array | On the array | The server's WWPN isn't there |

On Cisco, also check that the port is in the right **VSAN**: `show vsan membership`.

## A link between switches is down or isolated

1. Look at the reason: `switchshow` or `islshow` on Brocade, `show interface fc1/1` on Cisco.
2. **Down:** cable, SFP, speed, or the port is turned off.
3. **Isolated:** the settings don't fit. Common reasons are the same domain ID, zoning that's different on both sides, or different default zones.

!!! danger "Isolated is a protection"
    Don't delete the zoning on one side to join them. Find the difference first, and compare **both** sides. Otherwise you can remove the zoning of the whole fabric.

## It works, but it's slow

| Look for | Brocade | Cisco MDS |
|---|---|---|
| Errors that **still grow** | `porterrshow` | `show interface counters` |
| Weak light | `sfpshow <port>` | `show interface transceiver details` |
| A device that takes data too slowly | MAPS alerts, and `tim_txcrd_z` in `portstatsshow` | Port monitor, slow drain |

- Counters show the total since the last reset. **Look twice, some minutes apart**
- A slow device hurts others that share its links. So the server that complains is often not the one with the fault

## Verify

- The server sees **all** its paths, and not only one
- The error counters don't grow any more
- Write down cause and fix

More detail: [Fabric OS](../../../san/brocade/fabric-os/troubleshooting/index.md), [Cisco MDS](../../../san/cisco/mds/troubleshooting/index.md) and [known problems with labs and practice tests](known-issues.md).
