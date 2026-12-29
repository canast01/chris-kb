---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Brocade Fabric OS problems: a host that cannot see storage, ports with errors, split fabrics, slow devices and health alerts."
---
# FabricOS — Common Issues

<div class="kb-summary">
Fix common Brocade problems: a host that can't see its storage, ports with errors, split fabrics, slow devices and health alerts.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
q1: "Does the port show Online?" {shape: diamond}
q2: "Is the host in the name server?" {shape: diamond}
q3: "Is it in the active zoning?" {shape: diamond}
port: "Check the cable, SFP and port"
login: "Check the host's adapter and driver"
zone: "Fix the zoning through a change"
arr: "Check the array's host access"
q1 -> port: "No"
q1 -> q2: "Yes"
q2 -> login: "No"
q2 -> q3: "Yes"
q3 -> zone: "No"
q3 -> arr: "Yes"
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Command names and options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- **Access:** a switch login that can only read is enough for the checks
- **Gather first:** the time it started, the switch and port, and what changed just before
- **Changes:** get approval before you change a port or zoning

!!! warning "Check the other fabric first"
    Before you turn off a port, reseat a part or change zoning, make sure every affected host has **working paths through the other fabric**. Otherwise you could cut off its storage.

## A Host Can't See Its Storage

Follow the diagram. These only read:

```bash
switchshow
nodefind <host-wwn>
cfgactvshow
cfgtransshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| What you see | What to do |
|---|---|
| The port isn't `Online` | See [Port Is Down or Has Errors](#port-is-down-or-has-errors) |
| `No device found` | The host hasn't logged in to the fabric. Check its adapter, driver and cable |
| The host is in the fabric but not in the active zoning | Compare the zoning with your approved design, then fix it through a change |
| The zoning is right | Check that the array gives this host access to the volumes |
| `cfgtransshow` shows an open change | Someone is changing the zoning. **Find out who first** |

`cfgenable` replaces the active zoning on the **whole fabric**. Save a backup and compare it with the approved zoning before you run it.

## Port Is Down or Has Errors

```bash
portshow <port>
sfpshow <port>
porterrshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Run `porterrshow` twice, a few minutes apart. **Old errors don't matter. Numbers that keep going up do.**

| Counter | What it counts |
|---|---|
| **crc err** | Frames that arrived damaged |
| **crc g_eof** | Damaged frames that nobody had marked as bad yet. **This points to the link where the damage started** |
| **enc in**, **enc out** | Signal errors inside or between frames. Often a cable, SFP or dirty connector |
| **disc c3** | Frames that were thrown away. Often a slow device or too much traffic |

1. Compare the light levels in `sfpshow` with the limits for **that** SFP model
2. Clean and reseat the connectors, one end at a time
3. Replace the cable or SFP, **one part at a time**, so you know which one fixed it
4. Watch the counters again

To turn a port back on, use `portenable <port>`. If it was turned off with `portcfgpersistentdisable`, use `portcfgpersistentenable <port>`. **Find out who turned it off, and why, first.**

## The Fabric Has Split

Some switches are missing from `fabricshow`, or a link shows `segmented`.

```bash
fabricshow
switchshow
islshow
errdump
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`switchshow` gives the reason next to the port:

| Reason | What it means |
|---|---|
| **Zone conflict: cfg mismatch** | Both sides have zoning turned on, and it's different |
| **Zone conflict: content mismatch** | The same name has different members. **Even a different order counts** |
| **Zone conflict: type mismatch** | The same name is used for two kinds of thing, such as a zone and an alias |
| **Domain overlap** | Both switches have the same fixed domain ID |
| **Authentication failure**, or a security policy | One side doesn't accept the other |

!!! danger "Don't clear zoning to make the switches join"
    `cfgclear` and `cfgdisable` can remove or turn off zoning, and **cut hosts off from storage**. Aborting an open change with `cfgtransabort` doesn't fix a zone conflict. Decide which zoning is right, back up both sides, and get a second person to check it. Changing a domain ID also interrupts the switch.

## The Main Switch Changed

One switch in each fabric is the **principal** switch. A new one can be chosen when links fail or switches restart. Check what happened first:

```bash
fabricshow
fabricprincipal --show
errdump
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

This is often harmless once the fabric is stable. **Don't force it back during the day:** `fabricprincipal --enable -force` rebuilds the fabric. Even then, Broadcom doesn't guarantee which switch will be chosen.

## A Slow Device Is Holding Up Others

If one device takes frames too slowly, other hosts on the same links slow down too.

```bash
mapsdb --show congestion
sddquarantine --show
porterrshow
portperfshow -t 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

1. Find the port that MAPS names, and the device on it
2. Check that device: load, driver, firmware and link speed
3. If it hurts many hosts, agree with its owner what to do next. **Turning off its port cuts it off from storage on this fabric**

MAPS can move a slow device's traffic to a lower priority. This is called quarantine (SDDQ).

## The Switch Isn't Healthy

```bash
mapsdb --show
sensorshow
psshow
fanshow
tempshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`mapsdb --show` gives the overall state, and the rules behind it. Replace failed fans and power supplies soon, because a second failure could stop the switch.

## Zoning Changes Are Missing After a Restart

Compare `cfgshow` and `cfgactvshow` with your approved zoning, and look in `errdump` for merges and restores. **Don't enable a configuration until you know what changed.** `cfgsave` saves without turning zoning on. `cfgenable` does both.

## Verify resolution

- The error counters have stopped going up
- `fabricshow` lists every switch
- Each host has **all** its paths, not just one
- It stays that way through a busy period

## See also

- [Fabric OS — Diagnostics](diagnostics.md)
- [Fabric OS — Escalation](escalation.md)
- [Storage Latency](../../../../storage/troubleshooting/storage-latency/index.md)
