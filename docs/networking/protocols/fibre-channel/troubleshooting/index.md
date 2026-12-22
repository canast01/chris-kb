---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find Fibre Channel problems in order: link, login, zone, storage and server, with error counters for Brocade and Cisco and how to spot a slow device."
---
# FC Troubleshooting

<div class="kb-summary">
Go from the cable to the server, step by step. Don't change zones before you know that the link and the login are fine.

*Applies to: Brocade Fabric OS 9 and later · Cisco MDS NX-OS 9 and later*
</div>

## Before you begin

- **Is data at risk?** Check whether the server still has working paths. If yes, don't touch the good fabric.
- **Collect:** server, WWPN, switch port, storage port, and the time when it started.
- **Ask:** what was changed today? One server or many? One fabric or both?

---

## Find the step

```d2
direction: down

a: "Is the port online\non the switch?" {shape: diamond}
a1: "Cable, optic, speed,\nport switched off"
b: "Is the WWPN in\nthe name server?" {shape: diamond}
b1: "VSAN, port type,\nport security"
c: "Are both ports in\nan ACTIVE zone?" {shape: diamond}
c1: "Fix or activate\nthe zone"
d: "Does the storage show\nthe server as connected?" {shape: diamond}
d1: "Add the WWPN\non the storage"
e: "Assign the volume\nand rescan the server"

a -> a1: "No"
a -> b: "Yes"
b -> b1: "No"
b -> c: "Yes"
c -> c1: "No"
c -> d: "Yes"
d -> d1: "No"
d -> e: "Yes"
```

The commands for each step are on the page [Fabric Login](../fabric-login/index.md#which-step-fails).

---

## Read the counters

The numbers count since the last reset, which may be years ago. **Look twice, 10 minutes apart.** Only a number that grows is a problem.

```text
# Brocade
porterrshow
portstatsshow <port>
sfpshow <port>

! Cisco MDS
show interface fc1/1 counters
show interface fc1/1 transceiver details
```

| Brocade counter | Meaning | Look at |
|---|---|---|
| `crc g_eof` | Damaged frames that got damaged **on this link** | Cable, optic and connector of this port |
| `crc err` without `crc g_eof` | Frames that were already damaged before | Another port on the way |
| `enc out` | Errors between frames | Cable, optic, or wrong speed |
| `link fail`, `loss sync`, `loss sig` | The link was lost | Also grows when a server restarts, which is normal |
| `disc c3` | Frames thrown away, often because they waited too long | A slow device, or no route |

**Fix a bad link in this order:** clean both connectors, then replace the optic, then the cable, then try another port. Change one thing at a time, and check the counter after each.

---

## Slow, but no errors

Often, one slow device blocks others. A server or storage port doesn't take its frames quickly enough, and they pile up in the switches. **Other** servers then become slow too.

```text
# Brocade: ports that couldn't send because they had no credits
mapsdb --show
portstatsshow <port>        look at tim_txcrd_z

! Cisco MDS: the time a port waited
show interface fc1/1 counters        look at TxWait
```

| Cause | Solution |
|---|---|
| Server with an old, slow HBA next to fast storage | Faster HBA, or a limit for this server |
| Overloaded server | Fewer or smaller requests at once, or more ports |
| Link between switches is full | Add links |
| Long distance without enough credits | Set the port for the distance |

---

## Collect data for support

```text
# Brocade
supportsave

! Cisco MDS
show tech-support details
```

Collect it **before** you restart a switch or reset counters.

---

## Verify resolution

- [ ] Every server has all its [paths](../paths/index.md) in **both** fabrics
- [ ] The error counters didn't grow for an hour
- [ ] The zones are saved, and equal on all switches of the fabric

---

## Sources

- Broadcom: [portErrShow](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portErrShow.html)

## See also

- [Known Issues](known-issues.md)
- [Fabric Login](../fabric-login/index.md)
- [Paths](../paths/index.md)
