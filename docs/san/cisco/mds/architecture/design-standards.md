---
tags:
  - architecture
  - san
description: "Design rules for Cisco MDS fabrics: two fabrics, VSAN and domain numbers, zones, links between switches, models, limits and distance."
---
# Cisco MDS — Design Standards

<div class="kb-summary">
The rules to agree on before you build a fabric.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
h: "Hosts: one port to each fabric"
ea: "Edge switches A"
eb: "Edge switches B"
ca: "Core switches A"
cb: "Core switches B"
s: "Storage: ports on both fabrics"
h -> ea
h -> eb
ea -> ca: "port channel"
eb -> cb: "port channel"
ca -> s
cb -> s
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## The Rules

| Topic | Rule |
|---|---|
| **Fabrics** | Two, with nothing between them. Never link A to B |
| **VSANs** | Don't use VSAN 1. Use different numbers for A and B, such as 10 and 20, so that a wrong cable is easy to see |
| **Domain IDs** | Set them yourself, as **static**, and use each number once. In a VSAN, make all switches static or all preferred, never a mix |
| **Zones** | One host port with its storage ports. Or smart zoning, with every member marked |
| **Default zone** | Deny, on every switch |
| **Zone mode** | Enhanced, with one session at a time (`single-session`, from 8.4(2)) |
| **Links between switches** | A port channel with at least two cables. On a director, use different modules |
| **VSANs on a link** | Allow only the ones that you need |
| **Unused ports** | Shut down |
| **Time, logs, sign-in** | The same servers for every switch |

**Why static domain IDs?** A switch with a *preferred* ID can take another one. A switch with a *static* ID that's already taken isolates itself, and doesn't join. That's safer, but you need a list of the numbers. More: [Domain parameters](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_domain_parameters.html).

## Names

| Item | Pattern | Example |
|---|---|---|
| Switch | site, fabric, number | `dc1-mds-a-01` |
| VSAN | fabric, use | `FAB_A_PROD` |
| Alias | device, port | `esxi01_hba0` |
| Zone | host port, storage | `esxi01_hba0__array01` |

## Models

| Model | Ports | Type |
|---|---|---|
| 9124V, 9148V, 9396V | 24, 48 or 96, at 64G | Fabric switch |
| 9132T, 9148T, 9396T | 32, 48 or 96, at 32G | Fabric switch |
| 9220i | 12 at 32G, and IP ports for FCIP | Links between sites |
| 9706 | Up to **192** (4 modules) | Director |
| 9710 | Up to **384** (8 modules) | Director |
| 9718 | Up to **768** (16 modules) | Director |

Directors have two supervisors, so one can fail or be updated. Some fabric switches need licenses for their extra ports. The 9148S, 9396S and 9250i are no longer sold, and their support [ends soon](../release-notes.md#end-of-support).

## Limits for One Fabric

| Item | Current switches | With a 9396S, 9250i or 9148S |
|---|---|---|
| VSANs | 80 | 32 |
| Switches (domains) | 80 | 80 |
| Hops from host to storage | 7 | 7 |
| Devices in the name server | 20,000 | 10,000 |
| Active zones | 16,000 | 8,000 |
| Active zone members | 32,000 | 16,000 |

**One old switch lowers the limit for the whole fabric.** Some numbers have footnotes in [Cisco's list](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/configuration-limits/cisco-mds-9000-nx-os-configuration-limits-9x.html).

## Long Distances

A long link needs more buffer credits, or it can't run at full speed.

| Speed | Credits for each km (one way) |
|---|---|
| 8G | 4 |
| 16G | 8 |
| 32G | 16 |
| 64G | 32 |

**Example:** 50 km at 16G is 50 × 8 = **400 credits**. That's for full frames of about 2 KB. With 1 KB frames, you need twice as many. Extended credits work on directors, **not on fabric switches**. More: [Interface buffers](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/interfaces/cisco-mds-9000-nx-os-interfaces-configuration-guide-9x/configuring_interface_buffers.html).

## Check a Design

- [ ] Can any one switch, cable or power feed fail without cutting off a host?
- [ ] Is every domain ID on the list?
- [ ] Does each host have a path in both fabrics?
- [ ] Do the array, the adapters and the switch version support each other?

## See also

- [How It Works](how-it-works.md)
- [Deploy](../deploy/index.md)
- [Procedures](../operations/procedures.md)
